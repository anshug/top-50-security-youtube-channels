#!/usr/bin/env python3
"""Rebuild README.md, index.html and sitemap.xml from data.json: python3 build.py

Update the counts in data.json and the "checked" date first. Channels are ranked by subscribers, then by videos.
"""
import html, json
from datetime import date

D = json.load(open("data.json", encoding="utf-8"))
checked = date.fromisoformat(D["checked"])
UPDATED = f"{checked.day} {checked:%B %Y}"
SITE = "https://anshug.github.io/top-50-security-youtube-channels/"
E = html.escape
num = lambda s: float(s[:-1]) * {"K": 1e3, "M": 1e6}[s[-1]] if s[-1] in "KM" else float(s)
C = sorted(D["channels"], key=lambda r: (-num(r["subscribers"]), -num(r["videos"])))
month = lambda s: date.fromisoformat(s + "-01").strftime("%b %Y")
md_by = lambda r: " / ".join(f"[{n}]({u})" if u else n for n, u in r["run_by"])
ht_by = lambda r: " / ".join(f'<a href="{E(u)}" rel="noopener">{E(n)}</a>' if u else E(n) for n, u in r["run_by"])

md = "| Rank | Channel | Run by | Subscribers | Videos | Focus | Latest upload |\n|---:|---|---|---:|---:|---|---|\n"
ht = ""
for i, r in enumerate(C, 1):
    md += f'| {i} | [**{r["channel"]}**]({r["url"]}) | {md_by(r)} | {r["subscribers"]} | {r["videos"]} | {r["focus"]} | {month(r["latest_upload"])} |\n'
    ht += (f'<tr><td data-l="Rank" class="n">{i}</td><td data-l="Channel"><a class="tn" href="{E(r["url"])}" rel="noopener">{E(r["channel"])}</a></td>'
           f'<td data-l="Run by">{ht_by(r)}</td><td data-l="Subscribers" class="n">{r["subscribers"]}</td><td data-l="Videos" class="n">{r["videos"]}</td>'
           f'<td data-l="Focus">{E(r["focus"])}</td><td data-l="Latest upload">{month(r["latest_upload"])}</td></tr>\n')

ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "Dataset", "name": "Top 50 Security YouTube Channels", "url": SITE, "dateModified": D["checked"],
     "description": "50 cybersecurity YouTube channels, each led by a person and focused on teaching, ranked by subscribers, with video counts, focus, latest upload and who runs each one.",
     "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
     "creator": {"@type": "Person", "name": "Anshu Gupta", "url": "https://www.linkedin.com/in/fromanshu/"},
     "sameAs": "https://github.com/anshug/top-50-security-youtube-channels"},
    {"@type": "ItemList", "numberOfItems": len(C), "itemListElement": [
        {"@type": "ListItem", "position": i, "name": r["channel"], "url": r["url"]} for i, r in enumerate(C, 1)]}]}

for f, body in (("README.md", md), ("index.html", ht)):
    s = open("templates/" + f, encoding="utf-8").read()
    for k, v in {"LIST": body.rstrip(), "UPDATED": UPDATED, "LD": json.dumps(ld, ensure_ascii=False)}.items():
        s = s.replace("{{" + k + "}}", v)
    open(f, "w", encoding="utf-8").write(s)
open("sitemap.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{SITE}</loc><lastmod>{D["checked"]}</lastmod></url></urlset>\n')
print(len(C), "channels, checked", UPDATED)
