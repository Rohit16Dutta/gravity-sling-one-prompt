import pathlib, sys
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
budget = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    pg = b.new_page(viewport={"width": 800, "height": 450})
    pg.goto((ROOT / "game" / "index.html").as_uri() + "?capture=1")
    for i in range(pg.evaluate("game.LEVELS.length")):
        res = [pg.evaluate(f"(() => {{ const r = game.solveLevel({i}, {budget}, {s}); return [r.win, r.stars, +r.t.toFixed(1)]; }})()") for s in (1, 2, 3)]
        print("level", i + 1, res, flush=True)
    b.close()
