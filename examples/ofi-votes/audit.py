"""Reproduce OFI Form 13F checks offline using Python 3.10+."""
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
FIRST, LAST = "20230331", "20260930"
FACTOR = D("1.13585")


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def rounded(number):
    return int(number.to_integral_value(rounding=ROUND_HALF_UP))


def xml_rows(raw):
    cover, table = [ET.fromstring(x.strip()) for x in re.findall(rb"<XML>(.*?)</XML>", raw, re.S)]
    def field(node, key):
        return node.findtext(".//{*}" + key) or ""
    rows = []
    for i, node in enumerate(table, 1):
        rows.append([str(i)] + [field(node, k) for k in (
            "cusip", "nameOfIssuer", "sshPrnamtType", "putCall", "sshPrnamt", "value", "Sole", "Shared", "None")])
    return field(cover, "tableEntryTotal"), field(cover, "tableValueTotal"), rows


def replay(folder):
    wanted = defaultdict(set)
    for pos in read("positions.csv"):
        wanted[pos["period"]].add(pos["cusip"])
    def load(source):
        raw = (folder / (source["accession"] + ".txt")).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == source["sha256"]
        assert re.search(rb"CONFORMED PERIOD OF REPORT:\s*(\d+)", raw)[1].decode() == source["period"]
        return xml_rows(raw)
    ofi, peer = [], []
    for src in read("manifest.csv"):
        n, v, rows = load(src)
        assert (n, v) == (src["cover_rows"], src["cover_value"])
        ofi.extend([[src["period"], *row] for row in rows])
    for src in read("sources.csv"):
        dt, cik = src["period"], src["cik"]
        assert cik != "0001977602"
        for i, c, _, kind, option, shares, value, *_ in load(src)[2]:
            if c in wanted[dt] and kind == "SH" and not option and int(shares) >= 1000 and int(value) > 0:
                peer.append([dt, cik, i, c, shares, value])
    assert ofi == [list(r.values()) for r in read("positions.csv")]
    assert peer == [list(r.values()) for r in read("reference.csv")]
    print("Raw files and both extracts verified.")


def consensus(voters):
    counts = Counter(next(iter(v)) for v in voters.values() if len(v) == 1)
    if counts:
        price, n = counts.most_common(1)[0]
        if n >= 3 and n * 2 > sum(counts.values()):
            return price, n


def comparisons():
    panel = defaultdict(lambda: defaultdict(set))
    for r in read("reference.csv"):
        cents = rounded(D(r["value"]) * 100 / int(r["shares"]))
        panel[r["period"], r["cusip"]][r["cik"]].add(cents)
    for r in read("positions.csv"):
        res = consensus(panel.get((r["period"], r["cusip"]), {}))
        if res:
            yield r, D(res[0]) / 100, res[1]


def summarize(rows):
    return dict(rows=len(rows), shares=sum(int(r["shares"]) for r in rows),
                value=sum(int(r["value"]) for r in rows),
                copies=sum(r["sole"] == r["value"] != r["shares"] for r in rows),
                above=sum(int(r["sole"]) > int(r["shares"]) for r in rows))


def report():
    positions = read("positions.csv")
    assert all(r["type"] == "SH" and not r["option"] and r["none"] == r["shared"] == "0" for r in positions)
    later = []
    for src in read("manifest.csv"):
        dt = src["period"]
        group = [r for r in positions if r["period"] == dt]
        stats = summarize(group)
        assert stats["rows"] == int(src["cover_rows"])
        print(dt, stats)
        if dt == FIRST:
            assert stats["shares"] == int(src["cover_value"])
        else:
            assert stats["value"] == int(src["cover_value"])
            later.extend(group)
    print("After March 2023", summarize(later))
    data = list(comparisons())
    first = [(r,p,n) for r,p,n in data if r["period"] == FIRST]
    last = [(r,p,n) for r,p,n in data if r["period"] == LAST]
    for n, v in [("shares", "value"), ("value", "shares")]:
        print("March 2023", n, "times price compared to", v, "of", len(first),
              "exact", sum(rounded(int(r[n])*p)==int(r[v]) for r,p,_ in first),
              "within $1", sum(abs(int(r[n])*p-int(r[v]))<=1 for r,p,_ in first))
    for k in [D(1), FACTOR-D("0.00001"), FACTOR, FACTOR+D("0.00001")]:
        matches = [(r,p,n) for r,p,n in last if rounded(int(r["shares"])*p/k)==int(r["value"])]
        print("September 2026", k, len(matches), "of",len(last), "at least 10 votes",sum(n>=10 for _,_,n in matches),
              "difference",sum(int(r["shares"])*p-int(r["value"]) for r,p,_ in matches))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        replay(Path(sys.argv[1]))
    report()
