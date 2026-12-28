"""Replay ten selected 13F rows. Run with a folder of full EDGAR .txt files."""
import csv
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
import hashlib
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ORIGINAL = "0000093751-26-000507"


def dollars(shares, close):
    return int((D(close) * shares).quantize(D("1"), rounding=ROUND_HALF_UP))


def read_filing(folder, accession, expected_hash, quarter):
    raw = (folder / (accession + ".txt")).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_hash:
        raise ValueError(f"Unexpected file contents for {accession}")
    cover, table = [ET.fromstring(x.strip()) for x in re.findall(rb"<XML>(.*?)</XML>", raw, re.S)]
    if cover.findtext(".//{*}periodOfReport") != date.fromisoformat(quarter).strftime("%m-%d-%Y"):
        raise ValueError("Period mismatch")
    if len(table) != int(cover.findtext(".//{*}tableEntryTotal")):
        raise ValueError("Entry count mismatch")
    if sum(int(r.findtext("{*}value")) for r in table) != int(cover.findtext(".//{*}tableValueTotal")):
        raise ValueError("Summary mismatch")
    return table


def position(table, cusip):
    rows = [(i, int(r.findtext(".//{*}sshPrnamt")), int(r.findtext("{*}value")))
            for i, r in enumerate(table, 1) if r.findtext("{*}cusip") == cusip
            and r.findtext(".//{*}sshPrnamtType") == "SH" and r.find("{*}putCall") is None]
    if len(rows) != 1:
        raise ValueError(f"Expected a single share position for {cusip}")
    return rows[0]


def verify(folder):
    with (HERE / "state-street.csv").open() as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 10 or len({(r["quarter"], r["cusip"]) for r in rows}) != 10:
        raise ValueError("Expected 10 distinct observations")
    counts = [0, 0]
    for r in rows:
        q = r["quarter"]
        table = read_filing(folder, r["accession"], r["sha256"], q)
        i, n, v = position(table, r["cusip"])
        if (i, n, v) != tuple(int(r[k]) for k in ("row", "shares", "filed")):
            raise ValueError("Filing row mismatch")
        if q == "2026-06-30":
            old = read_filing(folder, ORIGINAL, r["original_sha256"], q)
            if position(old, r["cusip"])[1:] != (n, v):
                raise ValueError("June amendment changed this example")
        diff = v - dollars(n, r["close"])
        if diff != int(r["diff"]):
            raise ValueError("Closing-price calculation differs")
        ex, pay = map(date.fromisoformat, (r["last_ex"], r["pay_date"]))
        if not ex <= date.fromisoformat(q) or pay < ex:
            raise ValueError("Check dates")
        pending = pay > date.fromisoformat(q)
        ratio = D(diff) / n / D(r["last_div"])
        counts[pending] += 1
        print(q, r["ticker"], "pending" if pending else "paid", diff, f"{ratio:.3%}")
    return counts


if __name__ == "__main__":
    print("paid, pending", verify(Path(sys.argv[1])))
