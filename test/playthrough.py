"""Plays the whole game with the autoplay bot (exact fixed steps, as the video capture does) and logs
each level's result, saving a frame every N seconds.  usage: python playthrough.py <out_dir> [seconds] [every]"""
import pathlib, sys, json
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 70; every = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto((ROOT / "game" / "index.html").as_uri() + "?capture=1&budget=" + (sys.argv[4] if len(sys.argv) > 4 else "260"))
    last = None; t = 0.0; fps = 30; k = 0
    while t < secs:
        pg.evaluate("game.step(8)"); t += 1 / fps
        st = pg.evaluate("game.state()")
        key = (st["lvl"], st["phase"])
        if key != last: print(f"{t:6.2f}s", json.dumps(st)); last = key
        if t >= k * every: pg.screenshot(path=str(out / f"t{k:03d}.png")); k += 1
    print("errors:", errs or "none")
    b.close()
