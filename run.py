#!/usr/bin/env python3
"""Validate an attributed official-statistics extract and render portable outputs."""
from pathlib import Path
from html import escape
import argparse
import csv
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parent

def validate(doc):
    seen = set()
    series = []
    for metric, geography, unit, points in doc["series"]:
        if not all((metric, geography, unit, points)):
            raise ValueError("Incomplete series")
        for label, value, source in points:
            key = metric, geography, unit, label
            if not label or key in seen or type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError("Missing value or duplicate series key")
            if not source.startswith("https://"):
                raise ValueError("Provenance URL required")
            if (unit == "%" and not 0 <= value <= 100) or (unit in ("records", "per 1,000 residents") and value < 0) or (unit == "records" and type(value) is not int):
                raise ValueError("Observation violates measurement unit")
            seen.add(key)
            series.append((metric, geography, unit, label, value, source))
    if len(series) != doc["expected"]:
        raise ValueError("Unexpected coverage")
    return series

def render(doc, digest):
    cards = []
    options = []
    findings = doc.get("findings", [])
    for i, (metric, area, unit, points) in enumerate(doc["series"]):
        title = escape(f"{metric} · {area}")
        opts = []
        upper = max(abs(value) for _, value, _ in points) or 1
        lower = -upper if any(value < 0 for _, value, _ in points) else 0
        for label, value, source in points:
            opts.append(f'<tr><th scope="row">{escape(label)}</th><td>{value:g}<meter aria-label="{escape(label)}" min="{lower}" max="{upper}" value="{value}"></meter></td><td><a href="{escape(source,quote=True)}">Official source</a></td></tr>')
        options.append(f'<option value="{i}">{title}</option>')
        cards.append(f'<section data-group="{i}"><h2>{title}</h2><table><caption>{escape(unit)}</caption>{"".join(opts)}</table></section>')
    style='''*{box-sizing:border-box}body{max-width:1050px;margin:auto;padding:1rem;background:#f6f8fc;color:#172f39;font:1rem/1.5 system-ui,sans-serif}header,aside,section{padding:1rem;background:white;border:1px solid #d7e1e7;border-radius:9px;margin-bottom:1rem}header{background:#193e50;color:white}header a{color:#def7ff}h1{font-size:clamp(1.55rem,5vw,2.6rem);margin:0}h2{font-size:1.1rem}meter{width:100%;display:block}table{width:100%;border-collapse:collapse}th,td,caption{text-align:left}td,th{border-bottom:1px solid #d7e1e7;padding:.35rem}a{color:#064b68}select{max-width:100%;margin:.4rem 0 1rem}code{overflow-wrap:anywhere}'''
    title=escape(doc["title"])
    summary="".join(f"<li>{escape(f)}</li>" for f in findings)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{style}</style></head><body>
<header><p>UK DATA PORTFOLIO · OFFICIAL STATISTICS</p><h1>{title}</h1><p>{escape(doc["subtitle"])}</p><a href="observations.csv" download>Download observations CSV</a></header>
<aside><strong>Interpretation:</strong> {escape(doc["limitations"])}<ul>{summary}</ul></aside><main><label for="series">Filter indicator: </label><select id="series"><option value="">All indicators</option>{"".join(options)}</select>{"".join(cards)}</main>
<footer>Source snapshot SHA-256: <code>{digest}</code></footer><script>document.querySelector('#series').addEventListener('change', e => {{for(const panel of document.querySelectorAll('[data-group]')) panel.hidden = !!e.target.value && panel.dataset.group !== e.target.value;}});</script></body></html>'''

def main(test=False):
    raw=(ROOT / "source.json").read_bytes()
    doc=json.loads(raw)
    validated=validate(doc)
    digest=hashlib.sha256(raw).hexdigest()
    html=render(doc,digest)
    (ROOT / "index.html").write_text(html,encoding="utf-8")
    with (ROOT / "observations.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(("measure","geography","unit","period_or_category","value","source"))
        writer.writerows(validated)
    if test:
        assert html.count("data-group=")==len(doc["series"]) and digest in html
        with (ROOT / "observations.csv").open(encoding="utf-8",newline="") as f:
            assert len(list(csv.DictReader(f)))==doc["expected"]
        doc["series"][0][3].append(doc["series"][0][3][0])
        try: validate(doc)
        except ValueError: pass
        else: raise AssertionError("Duplicate category accepted")
    print(f'{len(validated)} attributed observations; export and HTML generated.' + (' Checks passed.' if test else ''))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test",action="store_true")
    main(parser.parse_args().test)
