# snowmap.py nl|fr <regio> <uit.png> : PNG-export van de sneeuwkaart (Sneeuwhoogte)
import sys, re
from playwright.sync_api import sync_playwright
lang, region, out = sys.argv[1:4]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx=b.new_context(viewport={"width":1600,"height":1500}, device_scale_factor=2, accept_downloads=True, locale="fr-BE" if lang=="fr" else "nl-BE")
    pg=ctx.new_page()
    pg.goto("https://sneeuw.info/sneeuwkaart", wait_until="load", timeout=90000); pg.wait_for_timeout(15000)
    if lang=="fr":
        pg.evaluate('()=>{history.pushState({},"","/fr/carte-neige"); dispatchEvent(new PopStateEvent("popstate"))}')
        pg.wait_for_timeout(10000)
    print("URL", pg.url, "| h1:", pg.evaluate("()=>document.querySelector('h1')?.innerText"))
    pg.get_by_role("button", name=re.compile(r"beeld downloaden|télécharger", re.I)).first.click(); pg.wait_for_timeout(2000)
    item=pg.get_by_text(re.compile(r"(Downloaden|Télécharger)\s+"+region, re.I)).first
    print("item:", item.inner_text())
    with pg.expect_download(timeout=120000) as d:
        item.click()
    d.value.save_as(out); print("bewaard", d.value.suggested_filename)
    b.close()
# Benelux: lege stroken links en rechts (buiten ons bereik) wegsnijden tot de site dat zelf doet
if region.lower() == "benelux":
    import subprocess, os
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "crop_benelux.py"), out, out], check=True)
