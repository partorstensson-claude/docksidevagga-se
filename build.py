#!/usr/bin/env python3
"""Bygger docksidevagga.se på alla språk från src/sida.sv.html + data/i18n.json. Inga beroenden.
  python3 build.py            -> sajten för publicering
  python3 build.py --preview  -> länkar pekar på index.html (förhandsvisning)
Säsongsläge: ändra data-season="vinter" till "sommar" i src/sida.sv.html och kör om."""
import json, os, sys, datetime
PREVIEW = "--preview" in sys.argv
SITE = "https://docksidevagga.se"
LANGS = ["sv", "en", "de", "da", "pl"]
NAME = {"sv": "Svenska", "en": "English", "de": "Deutsch", "da": "Dansk", "pl": "Polski"}
LOCALE = {"sv": "sv_SE", "en": "en_GB", "de": "de_DE", "da": "da_DK", "pl": "pl_PL"}
DT = {l: "https://docksidedowntown.se/" + ("" if l == "sv" else l + "/") for l in LANGS}
TR = json.load(open("data/i18n.json", encoding="utf-8"))
SRC = open("src/sida.sv.html", encoding="utf-8").read()
path = lambda l: "" if l == "sv" else l + "/"

def page(l):
    h = SRC
    missing = []
    if l != "sv":
        for sv, tr in sorted(TR[l].items(), key=lambda kv: -len(kv[0])):
            if sv not in h: missing.append(sv)
            h = h.replace(sv, tr)
        h = h.replace(">0454-120 90<", ">+46 454 120 90<")
    depth = path(l).count("/")
    rel = lambda t: "../" * depth + path(t) + ("index.html" if PREVIEW else "")
    menu = '<nav class="lang" aria-label="Language">' + "".join(
        f'<a href="{rel(t) or "./"}" hreflang="{t}" lang="{t}"{" aria-current=\"true\"" if t == l else ""}>{NAME[t]}</a>' for t in LANGS) + "</nav>"
    hre = "".join(f'<link rel="alternate" hreflang="{t}" href="{SITE}/{path(t)}">\n' for t in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{SITE}/">'
    for k, v in {"{R}": "../" * depth, "{CANON}": f"{SITE}/{path(l)}", "{HREFLANG}": hre, "{LOCALE}": LOCALE[l],
                 "{LANG}": l, "{LANGMENU}": menu, "{DT}": DT[l]}.items():
        h = h.replace(k, v)
    for m in missing: print("  hittade inte (", l, "):", m[:60])
    return h

if __name__ == "__main__":
    for l in LANGS:
        os.makedirs(path(l) or ".", exist_ok=True)
        open(os.path.join(path(l), "index.html"), "w", encoding="utf-8").write(page(l)); print("skrev", path(l) + "index.html")
    today = datetime.date.today().isoformat()
    alts = "".join(f'<xhtml:link rel="alternate" hreflang="{t}" href="{SITE}/{path(t)}"/>' for t in LANGS)
    urls = "".join(f"  <url><loc>{SITE}/{path(l)}</loc><lastmod>{today}</lastmod>{alts}</url>\n" for l in LANGS)
    open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n")
    print("skrev sitemap.xml")
