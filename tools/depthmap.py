# Gebruik: python3 depthmap.py nl|fr <model> <t UTC, bv. 2027-01-02T09> <view, bv. depth> <uit.png> [plaatsen]
# PNG-export van /weerkaarten, regio Ardennen-Eifel, met waarden op de kaart (en optioneel plaatsnamen).
# Andere regio: REGION=<begin van de knoptekst>, bv. REGION=Zuid-Nederland of REGION=Benelux.
# FR via pushState op sneeuw.info (geen netwerkverzoek naar infoneige.be).
import sys, re, os
from playwright.sync_api import sync_playwright
lang, model, t, view, out = sys.argv[1:6]
places = len(sys.argv) > 6
L = {"nl": ("Ardennen", "Waarden", "Plaatsen"), "fr": ("Ardenne", "Valeurs", "Lieux")}[lang]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 1400, "height": 1500}, device_scale_factor=2, accept_downloads=True,
                        locale="fr-BE" if lang == "fr" else "nl-BE")
    pg = ctx.new_page()
    q = f"?model={model}&view={view}&t={t}"
    pg.goto("https://sneeuw.info/weerkaarten" + q, wait_until="domcontentloaded", timeout=90000); pg.wait_for_timeout(12000)
    if lang == "fr":
        pg.evaluate('(q)=>{history.pushState({},"","/fr/cartes-meteo"+q); dispatchEvent(new PopStateEvent("popstate"))}', q)
        pg.wait_for_timeout(9000)
    print("titel:", pg.evaluate("()=>document.querySelector('h1')?.innerText"))
    pg.get_by_role("button", name=re.compile("^" + os.environ.get("REGION", L[0]))).first.click(); pg.wait_for_timeout(6000)
    pg.get_by_role("button", name=re.compile(L[1])).first.click(); pg.wait_for_timeout(3000)
    if places:
        pg.get_by_role("button", name=re.compile(L[2])).first.click(); pg.wait_for_timeout(3000)
    btn = pg.locator("button[aria-label*='PNG']").first
    with pg.expect_download(timeout=90000) as d:
        btn.click()
    d.value.save_as(out); print("bewaard", d.value.suggested_filename, pg.evaluate("()=>location.href"))
    b.close()
