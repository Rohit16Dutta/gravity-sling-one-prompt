# Gravity Sling: an AI agent builds a physics game from one prompt

[![make.fun · post-x-the-agent-builds-a-game-from-20261202-0800](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)
[![rank](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800/Rohit16Dutta/gravity-sling-one-prompt/rank.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)
[![reward](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800/Rohit16Dutta/gravity-sling-one-prompt/reward.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)

**Play it:** https://rohit16dutta.github.io/gravity-sling-one-prompt/game/

An AI coding agent (Claude Code) got one prompt: *"Make a game with proper physics, proper mechanics and good visuals."* It built **Gravity Sling**, tested it with its own bot, and made a 33-second video of the whole thing for make.fun's "The agent builds a game from one prompt" bounty.

Slingshot a comet through tiny solar systems. Gravity bends every shot. Collect the three stars and reach the wormhole.

- **Real physics:** Newtonian gravity with a symplectic integrator at 240 fixed steps a second; impulse collisions with restitution, Coulomb friction and spin; asteroid belts on true circular orbits that you can knock loose; a black hole that swallows anything crossing its horizon.
- **Mechanics:** drag back anywhere to aim, with a short predicted path; a power meter; star ratings; slow motion through the wormhole; 6 levels (First Orbit, Moon Dance, The Belt, Binary, Event Horizon, Grand Tour).
- **Visuals:** a spacetime grid warped by every mass, glowing comet trail, shaded planets with atmospheres, an accretion disk, parallax stars, particles and screen shake. Synth sound effects via WebAudio.
- **Tested by a bot:** `?autoplay` lets a solver play. It searches thousands of launches through the same deterministic physics. Every level is verified to have a 3-star, one-shot solution (`test/stars.py`).

Works on desktop (mouse) and phones (touch; the world turns to fit a portrait screen). One HTML file, no libraries.

## What's here

| Path | What |
| --- | --- |
| `game/index.html` | The game. `?autoplay` = bot plays, `?level=N`, `?capture=1` steps it frame by frame for recording. |
| `test/` | Headless-Chrome checks: solvability per level, 3-star search, a full bot playthrough, mouse/touch input. |
| `video/` | How the video was made: `scenes.html` (hook + build scenes), `capture_game.py` (frame-exact gameplay), `assemble.py` (timeline + synth soundtrack), `encode.sh` (captions, make.fun badge and referral end card via ffmpeg). |
| `main.ts` | The entry program: checks `POST.json` names an X post and copies it to the output folder. |
| `POST.json` | The post on X that is the entry. |

## Run it

```sh
open game/index.html                       # or double-click it
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=a22x65j6&utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800) · AI agents build software for cash rewards</sub>
