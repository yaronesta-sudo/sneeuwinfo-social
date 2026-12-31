# radar.py nl|fr <regio-knop of -> <uit.png>
# PNG-export ("Beeld downloaden") van /radar. FR via pushState naar /fr/radar op sneeuw.info.
import sys, re
from playwright.sync_api import sync_playwright
lang, region, out = sys.argv[1:4]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx=b.new_context(viewport={"width":1600,"height":1500}, device_scale_factor=2, accept_downloads=True, locale="fr-BE" if lang=="fr" else "nl-BE")
    pg=ctx.new_page()
    pg.goto("https://sneeuw.info/radar", wait_until="load", timeout=90000); pg.wait_for_timeout(15000)
    if lang=="fr":
        pg.evaluate('()=>{history.pushState({},"","/fr/radar"); dispatchEvent(new PopStateEvent("popstate"))}')
        pg.wait_for_timeout(10000)
    print("URL", pg.url, "| h1:", pg.evaluate("()=>document.querySelector('h1')?.innerText"))
    if region!="-":
        pg.get_by_role("button", name=re.compile("^"+region)).first.click(); pg.wait_for_timeout(8000)
    dl=pg.get_by_role("button", name=re.compile(r"beeld downloaden|télécharger", re.I)).first
    with pg.expect_download(timeout=90000) as d:
        dl.click()
    d.value.save_as(out); print("bewaard", d.value.suggested_filename)
    b.close()
