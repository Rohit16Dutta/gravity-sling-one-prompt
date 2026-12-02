"""Records the real game, frame-exact, with the autoplay bot playing one level.
Writes PNG frames and events.json (frame numbers of launches, stars and wins, for the sound track).
usage: python capture_game.py <out_dir> <level> <seconds> [budget]"""
import base64, json, pathlib, sys
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
level, seconds = int(sys.argv[2]), float(sys.argv[3]); budget = sys.argv[4] if len(sys.argv) > 4 else "2500"
FPS = 30
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto((ROOT / "game" / "index.html").as_uri() + f"?capture=1&video=1&level={level}&budget={budget}&score={sys.argv[5] if len(sys.argv) > 5 else 0}&shots={level - 1}")
    ev, prev = [], pg.evaluate("game.state()")
    for i in range(int(seconds * FPS)):
        data = pg.evaluate("game.step(8), document.getElementById('c').toDataURL('image/png')")  # 8 x 1/240 s = one frame
        (out / f"f{i:05d}.png").write_bytes(base64.b64decode(data.split(",", 1)[1]))
        st = pg.evaluate("game.state()")
        if st["totalShots"] > prev["totalShots"]: ev.append([i, "launch"])
        if st["stars"] > prev["stars"]: ev.append([i, "star", st["stars"]])
        if st["phase"] == "clear" and prev["phase"] != "clear": ev.append([i, "win"])
        if st["phase"] == "reset" and prev["phase"] != "reset": ev.append([i, "lose"])
        prev = st
    (out / "events.json").write_text(json.dumps(ev))
    print("level", level, "frames", int(seconds * FPS), "events", ev, "final", prev, "errors", errs or "none")
    b.close()
