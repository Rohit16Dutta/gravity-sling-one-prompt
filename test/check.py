"""Loads the game in headless Chrome: reports page errors, solves every level with the bot's search,
and saves a screenshot of each level mid-aim.  usage: python check.py <out_dir> [budget]"""
import pathlib, sys, time
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
budget = int(sys.argv[2]) if len(sys.argv) > 2 else 500
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    pg.goto((ROOT / "game" / "index.html").as_uri() + "?capture=1")
    n = pg.evaluate("game.LEVELS.length")
    for i in range(n):
        t = time.time()
        r = pg.evaluate(f"(() => {{ const r = game.solveLevel({i}, {budget}, 5); return {{win: r.win, stars: r.stars, t: +r.t.toFixed(2), ang: +r.ang.toFixed(3), pow: Math.round(r.pow)}}; }})()")
        print(f"level {i+1}: {r}  ({time.time()-t:.1f}s)")
    for i in range(n):
        pg.goto((ROOT / "game" / "index.html").as_uri() + f"?capture=1&level={i+1}")
        pg.evaluate("game.step(240 * 1.2)")   # bot is mid-drag
        pg.screenshot(path=str(out / f"level{i+1}.png"))
    print("errors:", errs or "none")
    b.close()
