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
    print("run:", pg.evaluate("()=>{const m=document.body.innerText.match(/(Modelrun|Run du mod)[^\\n]*/); return m?m[0]:''}"))
    # Neemt de site ?t= niet over, zoek dan op de tijdschuif de stap waarvan ?t= in de URL overeenkomt.
    def seturl_idx(i):
        pg.evaluate("""(i)=>{const e=document.querySelector('input[type=range][aria-label]');
          const set=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set; set.call(e,String(i));
          e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true}));}""", i)
        pg.wait_for_timeout(700)
        m = re.search(r"[?&]t=([0-9T-]+)", pg.evaluate("()=>location.href")); return m.group(1) if m else ""
    if os.environ.get("IDX"):
        got = seturl_idx(int(os.environ["IDX"])); pg.wait_for_timeout(6000); print("tijdstap:", got, "(index", os.environ["IDX"] + ")")
    elif f"t={t}" not in pg.evaluate("()=>location.href"):
        lo, hi = 0, int(pg.evaluate("()=>document.querySelector('input[type=range][aria-label]').max"))
        while lo < hi:
            mid = (lo + hi) // 2
            if seturl_idx(mid) < t: lo = mid + 1
            else: hi = mid
        got = seturl_idx(lo); pg.wait_for_timeout(6000)
        print("tijdstap:", got, "(gevraagd", t + ")")
        if got != t: print("LET OP: tijdstap wijkt af")
    pg.get_by_role("button", name=re.compile("^" + os.environ.get("REGION", L[0]))).first.click(); pg.wait_for_timeout(6000)
    if not os.environ.get("NOVALUES"):
        pg.get_by_role("button", name=re.compile(L[1])).first.click(); pg.wait_for_timeout(3000)
    if places:
        pg.get_by_role("button", name=re.compile(L[2])).first.click(); pg.wait_for_timeout(3000)
    btn = pg.locator("button[aria-label*='PNG']").first
    with pg.expect_download(timeout=90000) as d:
        btn.click()
    d.value.save_as(out); print("bewaard", d.value.suggested_filename, pg.evaluate("()=>location.href"))
    b.close()
