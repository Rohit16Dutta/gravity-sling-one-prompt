"""Renders video/scenes.html (the hook and the build scenes) to numbered 1920x1080 PNG frames in headless Chrome.

The build scene scrolls the game's real source, so the page is handed game/index.html as window.SRC first.
usage: python render_scenes.py <out_dir> [fps] [only_t ...]     (only_t: render just those times, for review)
"""
import base64
import pathlib
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def main() -> None:
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    fps = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    only = [float(x) for x in sys.argv[3:]]
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--allow-file-access-from-files"])
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto((HERE / "scenes.html").as_uri())
        mono = (HERE / "assets" / "JetBrainsMono-Bold.ttf").as_uri()
        page.evaluate(
            "async url => { const f = new FontFace('JBM', `url(${url})`, {weight: '700'}); await f.load(); document.fonts.add(f); }",
            mono,
        )
        page.evaluate("src => { window.SRC = src; }", (ROOT / "game" / "index.html").read_text(encoding="utf-8"))
        length = page.evaluate("LENGTH")
        times = only or [i / fps for i in range(int(length * fps))]
        for i, t in enumerate(times):
            url = page.evaluate(f"renderAt({t})")
            (out / f"s{i:05d}.png").write_bytes(base64.b64decode(url.split(",", 1)[1]))
        print("frames", len(times))
        browser.close()


if __name__ == "__main__":
    main()
