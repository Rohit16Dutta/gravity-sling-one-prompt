"""For each level, finds a winning shot that bends hard around the masses (turning angle) and prints
three star spots along it, so every level has a real 3-star line.  usage: python design_stars.py"""
import pathlib, json
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = r"""(li) => {
  const R = rng(1234 + li); let best = null;
  const w0 = makeWorld(li); w0.t = 1.35; placeMoons(w0);
  for (let k = 0; k < 12000; k++) {
    const ang = R() * TAU, pow = 250 + R() * (MAX_V - 250);
    const w = cloneWorld(w0); w.stars.forEach(s => s.got = true); launch(w, Math.cos(ang) * pow, Math.sin(ang) * pow);
    const path = []; let turn = 0, pa = null, hits = 0, out = false;
    while (w.comet.live) {
      stepWorld(w, DT);
      if (w.events.some(e => e.k === 'cb' || e.k === 'cr')) hits++;
      w.events.length = 0;
      const a = Math.atan2(w.comet.vy, w.comet.vx);
      if (pa !== null) { let d = a - pa; d = Math.atan2(Math.sin(d), Math.cos(d)); turn += Math.abs(d); }
      pa = a; path.push([w.comet.x, w.comet.y]); if (w.comet.x < 60 || w.comet.x > W - 60 || w.comet.y < 60 || w.comet.y > H - 60) out = true;
    }
    if (w.outcome !== "win" || hits || out) continue;
    const t = path.length * DT; if (t < 1.8 || t > 6) continue;
    const sc = turn - Math.abs(t - 3) * .2;
    if (!best || sc > best.sc) best = {sc, ang, pow, turn, t, path};
  }
  if (!best) return null;
  const n = best.path.length, pick = f => best.path[Math.floor(n * f)].map(Math.round);
  return {turn: +best.turn.toFixed(2), t: +best.t.toFixed(2), stars: [pick(.28), pick(.52), pick(.76)]};
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    pg = b.new_page(viewport={"width": 800, "height": 450})
    pg.goto((ROOT / "game" / "index.html").as_uri() + "?capture=1")
    for i in range(pg.evaluate("game.LEVELS.length")):
        print("level", i + 1, json.dumps(pg.evaluate(JS, i)), flush=True)
    b.close()
