# snowmap_view.py <lat> <lon> <zoom> <uit.png> [breedte hoogte] [nl|fr]: PNG-export van de huidige weergave van /sneeuwkaart rond een punt
import sys, re
from playwright.sync_api import sync_playwright
lat, lon, zoom, out = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
w, h = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (1400, 1100)
lang = sys.argv[7] if len(sys.argv) > 7 else "nl"
FIND = """() => { const el = document.querySelector('.leaflet-container'); if (!el) return false;
  const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); let f = el[k], seen = 0;
  const isMap = o => o && typeof o.setView === 'function' && o._container;
  while (f && seen++ < 400) { for (const v of [f.memoizedProps?.value, f.stateNode, f.memoizedState?.memoizedState]) { if (isMap(v)) { window.__m = v; return true; } if (v && isMap(v.map)) { window.__m = v.map; return true; } }
    let s = f.memoizedState; let n = 0; while (s && n++ < 30) { const m = s.memoizedState; if (isMap(m)) { window.__m = m; return true; } if (m && isMap(m.current)) { window.__m = m.current; return true; } s = s.next; }
    f = f.return; }
  // kinderen proberen
  return false; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, accept_downloads=True, locale="fr-BE" if lang == "fr" else "nl-BE")
    pg = ctx.new_page()
    pg.goto("https://sneeuw.info/sneeuwkaart", wait_until="load", timeout=90000); pg.wait_for_timeout(15000)
    if lang == "fr":
        pg.evaluate('()=>{history.pushState({},"","/fr/carte-neige"); dispatchEvent(new PopStateEvent("popstate"))}')
        pg.wait_for_timeout(10000)
    ok = pg.evaluate(FIND)
    if not ok:
        ok = pg.evaluate("""() => { for (const el of document.querySelectorAll('.leaflet-container *')) { const k = Object.keys(el).find(k => k.startsWith('__reactFiber')); if (!k) continue; let f = el[k], i = 0;
          while (f && i++ < 60) { let s = f.memoizedState, n = 0; while (s && n++ < 30) { const m = s.memoizedState; const c = m && (m.current ?? m); if (c && typeof c.setView === 'function' && c._container) { window.__m = c; return true; } s = s.next; }
            const v = f.memoizedProps?.value; if (v && v.map && typeof v.map.setView === 'function') { window.__m = v.map; return true; } f = f.return; } } return false; }""")
    print("kaart gevonden:", ok)
    pg.evaluate(f"() => {{ window.__m.options.zoomSnap = 0; window.__m.setView([{lat},{lon}], {zoom}, {{animate:false}}); }}")
    pg.wait_for_timeout(9000)
    pg.get_by_role("button", name=re.compile(r"beeld downloaden|télécharger", re.I)).first.click(); pg.wait_for_timeout(2000)
    items = pg.get_by_role("menuitem").all_inner_texts(); print("menu:", items)
    item = pg.get_by_role("menuitem", name=re.compile(r"weergave|deze kaart|huidig|vue|actuel", re.I)).first
    with pg.expect_download(timeout=120000) as d:
        item.click()
    d.value.save_as(out); print("bewaard", d.value.suggested_filename)
    b.close()
