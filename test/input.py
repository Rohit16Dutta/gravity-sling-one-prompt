"""Human-input test: drags the slingshot with the mouse in real time (desktop) and touch-size portrait,
checks the comet launches, and saves screenshots."""
import pathlib, sys, time
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    for name, vp in (("desktop", (1280, 720)), ("phone", (390, 844))):
        pg = b.new_page(viewport={"width": vp[0], "height": vp[1]}, has_touch=name == "phone")
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto((ROOT / "game" / "index.html").as_uri()); time.sleep(1.2)
        cxp, cyp = vp[0] / 2, vp[1] / 2
        pg.mouse.move(cxp, cyp); pg.mouse.down()
        dx, dy = (-120, 40) if name == "desktop" else (-40, -110)
        for i in range(1, 16): pg.mouse.move(cxp + dx * i / 15, cyp + dy * i / 15); time.sleep(.02)
        time.sleep(.3); pg.screenshot(path=str(out / f"{name}-aim.png"))
        pg.mouse.up(); time.sleep(.6)
        st = pg.evaluate("game.state()"); pg.screenshot(path=str(out / f"{name}-fly.png"))
        print(name, st, "errors:", errs or "none")
        pg.close()
    b.close()
