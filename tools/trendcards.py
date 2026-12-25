# Gebruik: python3 trendcards.py nl|fr <uitmap>
# Optioneel derde argument "rij,kolom" (0-telling, rij 0 = Hoge Venen, kolom 0 = eerste dag) selecteert de detailcel.
# Maakt matrix.png, detail.png en bron.png van de sectie "Tendens dag 8-15" op /expert (device scale 2).
import sys, json
from playwright.sync_api import sync_playwright
from PIL import Image
lang, outdir = sys.argv[1], sys.argv[2]
cell = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
T = {"nl": ("Verwachting","geen pijl","Plaats met het hoogste aandeel","Aandeel berekeningen met sneeuw"),
     "fr": ("Prévision","pas de flèche","Lieu avec la part","Part des calculs avec neige")}[lang]
JS = """(t)=>{
 const sec=document.querySelector('#expert-trend'); const sr=sec.getBoundingClientRect();
 const all=[...sec.querySelectorAll('*')];
 const find=(s,exact)=>all.filter(e=>e.children.length===0 && (exact? e.textContent.trim().toLowerCase()===s.toLowerCase() : e.textContent.trim().startsWith(s)));
 const card=(e)=>{let p=e; while(p && p!==sec){const cs=getComputedStyle(p); if(parseFloat(cs.borderTopWidth)>0 && parseFloat(cs.borderRadius)>4) return p; p=p.parentElement;} return e;};
 const r=(e)=>{const b=e.getBoundingClientRect(); return [b.top-sr.top,b.bottom-sr.top];};
 const head=find(t[0],true)[0]; const leg=find(t[1],false)[0]; const det=find(t[2],false)[0]; const src=find(t[3],false).pop();
 return {grid:r(card(head)), legend:r(leg), detail:r(card(det)), src:r(src.parentElement)};
}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg=b.new_page(viewport={"width":1400,"height":1600},device_scale_factor=2,locale="fr-BE" if lang=="fr" else "nl-BE")
    pg.goto("https://sneeuw.info/expert",wait_until="load",timeout=60000); pg.wait_for_timeout(8000)
    if lang=="fr":
        pg.evaluate('()=>{history.pushState({},"","/fr/expert"); dispatchEvent(new PopStateEvent("popstate"))}'); pg.wait_for_timeout(8000)
    sec=pg.locator("#expert-trend"); sec.scroll_into_view_if_needed(); pg.wait_for_timeout(4000)
    if cell:
        cells=sec.locator("button[aria-pressed]"); n=cells.count(); cols=n//6
        cells.nth(cell[0]*cols+cell[1]).click(); pg.wait_for_timeout(1500)
        print("detail:", cells.nth(cell[0]*cols+cell[1]).get_attribute("aria-label"))
    pg.add_style_tag(content="header,.sticky,[class*=sticky]{position:static!important} [aria-label*=eedback],button:has-text('Feedback'){display:none!important}")
    pg.wait_for_timeout(800)
    box=pg.evaluate(JS, list(T)); print(json.dumps(box))
    sec.screenshot(path=f"{outdir}/sectie.png"); b.close()
im=Image.open(f"{outdir}/sectie.png").convert("RGB"); W=im.width; s=2
def cut(a,bb,pad=12): return im.crop((0,max(0,int(a*s)-pad),W,min(im.height,int(bb*s)+pad)))
cut(box["grid"][0], box["legend"][1]).save(f"{outdir}/matrix.png")
cut(*box["detail"]).save(f"{outdir}/detail.png")
cut(*box["src"],pad=6).save(f"{outdir}/bron.png")
print("ok")
