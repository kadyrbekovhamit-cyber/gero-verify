"""Offline check of the 2026 sample, optionally against complete EDGAR text submissions."""
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent


def records(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def cents(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def extract(folder, filing, securities):
    accession = filing["accession"]
    raw = (folder / (accession + ".txt")).read_bytes()
    if hashlib.sha256(raw).hexdigest() != filing["sha256"]:
        raise ValueError("Check EDGAR file bytes for " + accession)
    cover, table = [ET.fromstring(s.strip()) for s in re.findall(rb"<XML>(.*?)</XML>", raw, re.S)]
    period = cover.findtext(".//{*}periodOfReport")
    if period != filing["quarter"][5:] + "-" + filing["quarter"][:4]:
        raise ValueError("Unexpected as-of date")
    if len(table) != int(cover.findtext(".//{*}tableEntryTotal")):
        raise ValueError("Check row count")
    if sum(int(r.findtext("{*}value")) for r in table) != int(cover.findtext(".//{*}tableValueTotal")):
        raise ValueError("Check summary amount")
    for i, row in enumerate(table, 1):
        c = row.findtext("{*}cusip")
        if c not in securities or row.find("{*}putCall") is not None:
            continue
        n = row.findtext(".//{*}sshPrnamt")
        if row.findtext(".//{*}sshPrnamtType") != "SH" or int(n) < 10000:
            continue
        yield (filing["quarter"], accession, str(i), c, securities[c],
               row.findtext("{*}otherManager") or "", n, row.findtext("{*}value"))


def run(folder=None):
    filings = records("filings.csv")
    selected = {f["quarter"]: f for f in filings if f["screen_version"] == "1"}
    if len(filings) != 129 or len(selected) != 111:
        raise ValueError("History should contain 129 files and 111 quarterly screens")
    rows = records("rows.csv")
    prices = records("closes.csv")
    by_key = {(p["period"], p["cusip"]): p for p in prices}
    if len(by_key) != 45 or len(prices) != 45:
        raise ValueError("Expected 45 distinct security/quarter pairs")
    for period in sorted({p["period"] for p in prices}):
        filing = selected[period]
        group = [r for r in rows if r["period"] == period]
        names = {c: p["ticker"] for (d, c), p in by_key.items() if d == period}
        if len(names) != 15 or len(group) != int(filing["observations"]):
            raise ValueError("Incomplete quarter")
        if folder:
            actual = list(extract(folder, filing, names))
            if actual != [tuple(r.values()) for r in group]:
                raise ValueError("Selected rows differ from the filing")
        medians = defaultdict(list)
        hits = [0, 0]
        delta = 0
        for r in group:
            if r["acc"] != filing["accession"] or r["sym"] != names[r["cusip"]]:
                raise ValueError("Unexpected filing or ticker")
            n, v = int(r["shares"]), int(r["value"])
            p = by_key[period, r["cusip"]]
            pair = [Decimal(p[k]) for k in ("previous_close", "last_close")]
            price = Decimal(v) / n
            medians[r["cusip"]].append(price)
            for i, quote in enumerate(pair):
                hits[i] += cents(price) == quote
            delta += v - int((pair[1] * n).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        median_hits = [sum(cents(median(medians[c])) == Decimal(by_key[period, c][k])
                           for c in names) for k in ("previous_close", "last_close")]
        print(period, len(group), hits, median_hits, delta)
        yield (len(group), *hits, *median_hits, delta)


if __name__ == "__main__":
    list(run(Path(sys.argv[1]) if len(sys.argv) > 1 else None))
