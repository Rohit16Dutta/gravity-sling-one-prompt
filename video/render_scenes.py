"""Renders video/scenes.html (the hook and the build) to numbered 1920x1080 PNG frames.

usage: python render_scenes.py <out_dir> [fps] [only_t ...]
"""
import base64, pathlib, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
fps = int(sys.argv[2]) if len(sys.argv) > 2 else 30
only = [float(x) for x in sys.argv[3:]]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                          args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.goto((HERE / "scenes.html").as_uri())
    font = (HERE / "assets" / "JetBrainsMono-Bold.ttf").as_uri()
    pg.evaluate(f"(async () => {{ const f = new FontFace('JBM', 'url({font})', {{weight: '700'}}); await f.load(); document.fonts.add(f); }})()")
    pg.evaluate("s => { window.SRC = s; }", (ROOT / "game" / "index.html").read_text(encoding="utf-8"))
    times = only or [i / fps for i in range(int(pg.evaluate("LENGTH") * fps))]
    for i, t in enumerate(times):
        data = pg.evaluate(f"renderAt({t})")
        (out / f"s{i:05d}.png").write_bytes(base64.b64decode(data.split(",", 1)[1]))
    print("frames", len(times))
    b.close()
