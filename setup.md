# Project Blueprint: Crater Runner (Web-Playable Python Game)

## 1. Builder Profile & Coding Style Rules (CRITICAL)
The project owner is a **non-technical builder** using this project to read Python code and become familiar with how software and games are structured. Both **Google Antigravity** and **Claude Code** must strictly follow these rules whenever writing, editing, or reviewing code:
- **Optimize for Readability:** Write clean, beginner-friendly, explicit Python. Avoid dense one-liners, complex list comprehensions, metaclasses, decorators, or unnecessary abstractions.
- **Plain-English Naming:** Use descriptive variable and function names (e.g., `rover_jump_velocity` instead of `vy`, `check_laser_hit_rock()` instead of `chk_col()`).
- **Educational Comments:** Add clear docstrings at the top of every file and function explaining its role in the game. Inside functions, add plain-English comments explaining *why* a math formula or game rule works the way it does.
- **Tunable Control Panel:** Store every gameplay constant (gravity, rover speed, jump height, colors, spawn rates) in `src/settings.py` with comments explaining what happens if the builder edits that number.

## 2. Project Goal & Live Hosting Target
Build an original, browser-playable 2D side-scrolling arcade game inspired by *Moon Patrol* (working title: **Crater Runner**).
- **Live Destination:** Published on `grantbuildswithai.com` via GitHub Pages (e.g., `grantbuildswithai.com/crater-runner/` when hosted in a `crater-runner` repository under the same GitHub account).
- **Intellectual Property & Zero External Assets:** All graphics must be drawn via Python code (`pygame.draw` shapes, polygons, and custom pixel-style primitives) and all audio synthesized in Python (`pygame.sndarray` / `array`). Do NOT use copyrighted sprites, external image files, or external `.mp3`/`.wav` files that could infringe copyright or fail to load on the web.

## 3. Tech Stack
- **Language:** Python 3.12+
- **Game Library:** `pygame-ce` (Pygame Community Edition, e.g., 2.5.8+)
- **Web Compiler:** `pygbag` (compiles Python + Pygame to WebAssembly for static GitHub Pages hosting)
- **Canvas Size:** 800x450 pixels at 60 FPS (with a clean retro arcade HUD)

## 4. Environment & Dependency Setup
Run these commands in the terminal to initialize the local Python environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install pygame-ce pygbag
```
Also create a `requirements.txt` in the project root containing:
```text
pygame-ce
pygbag
```

## 5. Modular File Structure
Keep individual Python files small (under ~150–200 lines each) and separated by responsibility so the builder can inspect one game mechanic at a time:
```text
crater-runner/
├── setup.md               # Master project blueprint (Single Source of Truth)
├── CLAUDE.md              # Pointer instructing Claude Code to follow setup.md
├── HANDOFF.md             # Running log of what each AI agent built or reviewed last
├── README.md              # Simple instructions on how to run locally & link to live site
├── requirements.txt       # Python dependencies (pygame-ce, pygbag)
├── .gitignore             # Ignore .venv/, __pycache__/, and build/
├── main.py                # Main game loop & state manager (Start -> Playing -> Game Over)
├── src/
│   ├── __init__.py        # Makes src a clean Python package
│   ├── settings.py        # "Control Panel" of all game numbers, speeds, physics, and colors
│   ├── sounds.py          # Retro arcade sound synthesizer (lasers, jumps, explosions)
│   ├── terrain.py         # Scrolling lunar ground, craters, hills, and bomb-impact craters
│   ├── rover.py           # 6-wheeled moon rover, wheel bounce, jumping, and dual weapons
│   ├── enemies.py         # Rocks, mines, patrolling UFOs, and falling enemy bombs
│   └── hud.py             # Scoreboard, distance progress bar (Checkpoints A–E), and lives display
└── .github/
    └── workflows/
        └── deploy.yml     # Auto-builds pygbag Wasm bundle and deploys to GitHub Pages
```

## 6. Core Gameplay Mechanics
1. **3-Layer Parallax Background:**
   - Layer 1 (Slowest, 0.1x scroll): Distant starfield and ringed planet.
   - Layer 2 (Medium, 0.3x scroll): Jagged lunar mountain range.
   - Layer 3 (Full speed, 1.0x scroll): Foreground lunar crust with craters and hills.
2. **Controls (Support Arrow Keys, WASD, and On-Screen Click/Touch Fallback):**
   - `Right Arrow` / `D`: Accelerate forward scroll speed.
   - `Left Arrow` / `A`: Brake / slow down scroll speed.
   - `Up Arrow` / `W`: Jump over craters and ground hazards.
   - `Space`: Simultaneously fire **both** a forward laser (destroys rocks/mines) and an upward missile (destroys UFOs).
3. **Interactive Terrain & Physics:**
   - The rover's 3 sets of wheels visually follow the height contour of the ground and bounce smoothly.
   - Enemy UFO bombs that miss the rover explode on ground impact and **carve a brand-new crater** into the terrain ahead.
4. **Progression:**
   - Reach Checkpoints `A` through `E` to earn time-bonus points and advance to faster, higher-scoring sectors.

## 7. Web Browser (`pygbag`) Compatibility Rules
To ensure the game runs smoothly on `grantbuildswithai.com` without freezing the browser tab:
- **Root Entry Point:** `main.py` MUST live in the repository root.
- **Async Game Loop:** `main.py` MUST run via `asyncio.run(main())` and execute `await asyncio.sleep(0)` once at the end of every frame inside the main loop.
- **No Blocking Calls:** Never use `time.sleep()`, `input()`, or synchronous network calls.
- **Audio Unlock Overlay:** Include a "Click or Press Any Key to Start" screen on launch so modern web browsers allow audio playback after user interaction.
- **Clean Local Web Builds:** Avoid keeping `.venv/` inside the folder when running `pygbag --build .` locally (otherwise `pygbag` tries to pack `.venv/`). Keep `.venv` outside the repo or build from a clean `git archive` export. GitHub Actions is unaffected because it has no `.venv/` folder.

## 8. Multi-Agent Collaboration & Code Review Protocol
**Google Antigravity** and **Claude Code** share this Git repository. Both agents must follow this protocol on every session:
1. **Before Starting:** Run `git pull` and read `HANDOFF.md` to see what the other agent just built, changed, or flagged.
2. **Phased Building:** Build and verify in 3 distinct phases, pausing after each phase to explain what each new Python file does in plain English:
   - **Phase 1 (World & Rover):** Create repo scaffolding (`CLAUDE.md`, `HANDOFF.md`, `requirements.txt`, `.gitignore`, `.github/workflows/deploy.yml`), `settings.py`, `terrain.py`, `rover.py`, and `main.py`. Verify the rover drives across scrolling craters and jumps smoothly.
   - **Phase 2 (Weapons & Hazards):** Add `enemies.py` (rocks, mines, UFOs, falling bombs that carve new craters) and dual-axis shooting.
   - **Phase 3 (Arcade Polish & Web Build):** Add `hud.py` (checkpoints, score, lives), `sounds.py`, and Start/Game Over screens. Run `pygbag --build .` and verify in a local browser (`http://localhost:8000`) with zero console errors.
3. **When Reviewing Code:** Check for:
   - `pygbag` web-compatibility issues (missing `await asyncio.sleep(0)`, blocking calls, unsupported audio formats).
   - Overly dense or complex Python syntax that violates Section 1's readability rules.
   - Gameplay edge cases (e.g., rover wheels clipping through steep crater edges, impossible obstacle spawns).
   - Present review suggestions as clear, numbered options in plain English before modifying files.
4. **Before Finishing Any Session:** Update `HANDOFF.md` with:
   - Date and which agent ran (`Antigravity` or `Claude Code`).
   - A 3-bullet plain-English summary of changes made.
   - Recommended next step for the next session.
   - Commit changes to Git with a clear commit message.

## 9. Automated GitHub Pages Deployment (`.github/workflows/deploy.yml`)
Create `.github/workflows/deploy.yml` using the official GitHub Pages Actions (`actions/upload-pages-artifact` and `actions/deploy-pages`) so every push to `main` automatically compiles the WebAssembly build and publishes it:
```yaml
name: Build and Deploy Crater Runner to GitHub Pages

on:
  push:
    branches: ["main"]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: "pages"
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Build WebAssembly bundle with pygbag
        run: pygbag --build .

      - name: Upload artifact for GitHub Pages
        uses: actions/upload-pages-artifact@v3
        with:
          path: build/web

  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    needs: build
    steps:
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
```

### One-Time GitHub Setup for `grantbuildswithai.com`
1. Create a new repository under your GitHub account named **`crater-runner`** and push this project to `main`.
2. In the repository on GitHub, go to **Settings → Pages**.
3. Under **Build and deployment → Source**, select **GitHub Actions**.
4. Once the workflow finishes, your game will be live at **`https://grantbuildswithai.com/crater-runner/`** (GitHub Pages automatically maps project repositories under your account to subpaths on your custom domain).

---

## 10. Team Split & Branch Workflow ("Who's Doing What")
To avoid merge conflicts, **Antigravity** and **Claude Code** work on separate Git branches and own separate files during each phase. Each agent pulls `main` before starting a new branch, pushes its branch when done, and updates `HANDOFF.md`.

### Branch Naming Convention
- `antigravity/<short-task-name>` for Antigravity branches
- `claude/<short-task-name>` for Claude Code branches
- `foundation/<short-task-name>` for shared initial scaffolding

### Proposed Phase-by-Phase Split (Pending Builder & Claude Code Sign-Off)

| Phase | Antigravity Owns | Claude Code Owns | Integration & Review |
| :--- | :--- | :--- | :--- |
| **Foundation** | Repo scaffolding (`CLAUDE.md`, `AGENTS.md`, `HANDOFF.md`, `requirements.txt`, `.gitignore`, `.github/workflows/deploy.yml`) + `src/settings.py` | Reviews foundation PR, suggests any tweaks to `src/settings.py` or the split below | Builder signs off and merges into `main` |
| **Phase 1: World & Rover** | `src/terrain.py` (3-layer parallax stars/mountains + scrolling lunar ground & craters) | `src/rover.py` (6-wheeled rover, wheel bounce, jumping, keyboard/touch controls) | Antigravity wires `main.py` (async `pygbag` loop); Claude Code reviews Phase 1 |
| **Phase 2: Weapons & Hazards** | `src/enemies.py` (rocks, mines, patrolling UFOs, falling bombs that carve new craters) | Dual-axis weapons (forward laser + upward missile) in `src/rover.py` + collision hookups | Claude Code wires Phase 2 into `main.py`; Antigravity reviews Phase 2 |
| **Phase 3: Polish & Web Build** | `src/sounds.py` (synthesized retro audio) + `pygbag --build .` browser test | `src/hud.py` (score, Checkpoints A–E progress bar, lives, Start/Game Over screens) | Both review final build; merge to `main` to trigger GitHub Pages deploy |

### Shared Interface Agreements (So Both Agents Fit Together Smoothly)
- **All constants live in `src/settings.py`.** If either agent needs a new constant, add it to `src/settings.py` with a clear plain-English comment explaining what happens if the builder changes the number.
- **Scroll speed ownership (`main.py`):** `main.py` owns the current `scroll_speed` (reading Left/Right or A/D input and accelerating/braking smoothly) and passes it to both `terrain` and `rover` each frame.
- **Standard module methods:** Every game object follows the same `update(...)` and `draw(screen)` pattern:
  - `src/terrain.py`: `terrain.update(time_step, scroll_speed)` and `terrain.draw(screen)`
  - `src/rover.py`: `rover.update(time_step, scroll_speed, terrain)`, `rover.draw(screen)`, `rover.jump()`, and `rover.is_crashed` (`True`/`False`)
- **Terrain helpers (`src/terrain.py`):**
  - `get_ground_height_at(screen_x)` returns the Y coordinate of the ground (dipping down inside craters) so the rover's wheels can follow the surface smoothly.
  - `is_point_in_crater(screen_x)` returns `True` if `screen_x` is over a crater opening.
  - `carve_crater_at(screen_x, width)` blasts a new crater into the ground when a UFO bomb lands (Phase 2).
- **Crater crash rule (`src/rover.py`):** Rather than an unfair instant death if a tire barely clips a crater edge, the rover crashes once any grounded wheel sinks deeper than `CRATER_CRASH_DEPTH` pixels below `GROUND_BASE_Y`.
- **Braking + jumping wide craters (intentional playtest choice):** `SCROLL_SPEED_MIN` stays at `130.0` and `CRATER_MAX_WIDTH` at `74` for now — braking into a wide crater is meant to be risky so players need momentum for big jumps. We will playtest how this feels in Phase 1 and tune in `src/settings.py` if needed.

## 11. Phase 2 Plan — Claude Code's Part (added 2026-12-02)

### Steps
1. **`src/weapons.py` (new):** `Weapons` class. `fire(rover)` launches a forward laser (at wheel-hub height so it hits rocks and mines) and an upward missile (from the cabin) together, limited by `FIRE_COOLDOWN_SECONDS`. `update(time_step, enemies)` moves shots, asks `enemies.check_laser_hit()` / `check_missile_hit()`, and returns the points earned. Plus `draw(screen)` and `reset()`.
2. **`src/rover.py`:** add `rover.get_rect()` (a slightly forgiving hitbox for crashes) and light tire outlines so the wheels stand out against the dark mountains.
3. **`src/hud.py` (new, early start on Claude's Phase 3 file):** move the top bar and message-box drawing out of `main.py`, and add the score to the bar and the Game Over box.
4. **`main.py`:** create `EnemyManager` and `Weapons`, fire on `Space`, add points to `score`, crash when the rover's hitbox touches any rect from `enemies.get_rover_hazards()`, and reset enemies, weapons and score on a new run.

### Decisions (2026-12-02)
- Weapons live in a new `src/weapons.py` instead of inside `src/rover.py`, so both files stay under the ~200-line limit (Section 5). `setup.md` Section 10's table said "in `src/rover.py`"; this replaces that.
- `main.py`'s drawing helpers move into `src/hud.py` now (instead of Phase 3) so `main.py` stays under ~200 lines after the Phase 2 wiring.

### What "Done" Means — Tests and Pass Criteria (written before testing)
1. **Weapons (automated):** a laser destroys a rock placed ahead (+100 points) and a mine (+150); a missile destroys a UFO directly overhead (+300); holding fire never shoots more than once per `FIRE_COOLDOWN_SECONDS`. **Pass:** all four checks true.
2. **Collisions (automated):** driving into a rock, a mine or a falling bomb crashes the rover; jumping over a rock does not. **Pass:** all true.
3. **Fair ground (automated):** an autopilot with perfect jump timing that also shoots every rock and mine survives 60 s at cruise speed in at least 9 of 10 random runs. **Pass:** ≥ 9/10. (Before Antigravity's bomb fix this is 0/10 — see `HANDOFF.md` Session 8.)
4. **Game loop (automated, headless):** start → play → fire → crash → Game Over → restart runs with no errors, and score resets to 0 on restart. **Pass:** no errors, score resets.
5. **Browser:** the `pygbag` build loads, plays, fires and crashes with no new console errors. **Pass:** only pygbag's known `browserfs.min.js` 404 noise.
6. **Builder playtest:** you play it and say it feels fair. **Pass:** your OK.

## 12. Phase 3 Plan — Claude Code's Part (added 2026-12-02)

### Steps
1. **`src/checkpoints.py` (new):** `CheckpointTracker` counts distance and announces each named checkpoint (every `DISTANCE_PER_CHECKPOINT` pixels), adds `POINTS_PER_CHECKPOINT`, and starts a new lap after the last name.
2. **Lives:** the rover starts with `ROVER_STARTING_LIVES` (3). A crash costs one life; after a short pause (`RESPAWN_DELAY`) the rover respawns on a cleared stretch of ground. Losing the last life shows Game Over.
3. **`src/terrain.py` (small addition to Antigravity's file):** `clear_runway()` removes craters near the rover so a respawn never drops it straight into a hole.
4. **`src/hud.py`:** top bar shows score, the next checkpoint's name with a progress bar, and remaining lives as small rover icons; a banner announces each checkpoint.
5. **`main.py`:** wire in `SoundBank` (unlock on first click/key, jump/fire/explosion/crash/checkpoint sounds, `M` to mute), checkpoints and lives. `rover.jump()` and `weapons.fire()` return `True` when they actually happen, so sounds only play then.

### Decisions (2026-12-02)
- **Original checkpoint names instead of letters A–E** (keeps the game its own, see Section 2): Basalt Ridge, Dust Basin, Echo Rille, Glass Flats, Beacon Rim. Replaces `CHECKPOINT_LABELS` with `CHECKPOINT_NAMES` in `settings.py`.
- After the fifth checkpoint the names repeat as "Lap 2", "Lap 3"…; faster sectors per lap are left for later.
- Checkpoint logic lives in its own `src/checkpoints.py` so `main.py` stays under ~200 lines.

### What "Done" Means — Tests and Pass Criteria (written before testing)
1. **Checkpoints (automated):** driving `DISTANCE_PER_CHECKPOINT` announces the first name and adds `POINTS_PER_CHECKPOINT` exactly once; after the fifth name, lap 2 starts at the first name. **Pass:** all true.
2. **Lives (automated):** with 3 lives a crash leaves 2, the rover respawns after `RESPAWN_DELAY` uncrashed with no crater within 300 px ahead of it; the third crash shows Game Over; restarting gives 3 lives, score 0 and the first checkpoint again. **Pass:** all true.
3. **Sounds (automated, silent audio device):** jumping, firing, destroying something, crashing and reaching a checkpoint each trigger their sound; `M` mutes and unmutes. **Pass:** all true.
4. **Game loop (automated, headless):** start → play → crash → respawn → Game Over → restart runs with no errors; `main.py`, `hud.py` and `checkpoints.py` each stay under ~200 lines. **Pass:** no errors, sizes OK.
5. **Browser:** the `pygbag` build loads and plays with no Python errors, and the browser's audio is running after the first click. **Pass:** both true.
6. **Builder playtest:** you play it and say it feels good. **Pass:** your OK.

## 13. Jump Buffer Fix — Claude Code (approved by builder and built 2026-12-02)

### Why
After the wider natural crater gaps (PR #11), cruise speed is fair (10/10), but at boost (280) the perfect-timing autopilot survives only **2/10**, mixed speeds **1/10**. Cause (frame trace): craters often come in runs about 225 px apart; a jump carries the rover ~210 px, so it lands just before the next crater and must jump again at once. A hard landing makes the wheels bounce for ~0.2 s, and `rover.jump()` is ignored while no wheel touches the ground, so the press is lost and the rover rolls in. A human would feel this as "I pressed jump and nothing happened".

### Steps
1. **`src/rover.py`:** if jump is pressed while no wheel is touching, remember the press for `JUMP_BUFFER_SECONDS` (0.15 s) and jump the moment a wheel touches down. The buffer runs out, so it can never become a mid-air double jump.
2. **`src/settings.py`:** add `JUMP_BUFFER_SECONDS = 0.15`.
3. **`main.py`:** play the jump sound for buffered jumps too (the rover reports when it jumped).

### Measured beforehand (autopilot imitating a 0.15 s buffer, seeds 0–9, 60 s)
| Speed | Now | With buffer | Bounce removed instead |
| :--- | :--- | :--- | :--- |
| Cruise 220 | 10/10 | 10/10 | 10/10 |
| Boost 280 | 2/10 | 8/10 | 8/10 |
| Full boost 340 | 1/10 | 4/10 | 3/10 |
| Mixed | 1/10 | 8/10 | 3/10 |

Full boost stays hard on purpose (risk and reward, like braking through wide craters).

### What "Done" Means — Tests and Pass Criteria (written before testing)
1. **Buffer works (automated):** pressing jump during a landing bounce makes the rover jump as soon as a wheel touches, within 0.15 s. **Pass:** true.
2. **No double jump (automated):** pressing jump at the top of a jump (more than 0.15 s from landing) does nothing. **Pass:** true.
3. **Fairness (automated, real game code):** cruise 10/10, boost 280 at least 8/10, mixed at least 8/10. **Pass:** all three.
4. **No regressions:** Section 12 checks still 19/19; `rover.py` stays near ~200 lines. **Pass:** both.
5. **Builder playtest:** jumping feels responsive at boost. **Pass:** your OK.

### Decisions (2026-12-02)
- **Buffer is 0.2 s, not the planned 0.15 s.** Measured: a hard landing's bounce keeps the wheels off the ground for ~0.17 s, so with 0.15 s a press at the very start of the bounce was still lost. 0.2 s covers the whole bounce and is still far shorter than the 0.36 s from the top of a jump to landing, so no double jump.
- The rover's drawing code moved from `src/rover.py` to new `src/rover_drawing.py` (pixel-identical) so `rover.py` stays under ~200 lines (was 241 before this fix).

### Results (2026-12-02)
1. Buffer works: PASS (press mid-bounce, jump on touchdown after 0.167 s).
2. No double jump: PASS.
3. Fairness, real game code, seeds 0–9, 60 s: cruise **10/10**, boost 280 **10/10**, mixed **10/10** (full boost 340: 7/10, was 1/10). PASS.
4. Phase 3 checks 19/19; `rover.py` 186 lines, `rover_drawing.py` 83, `main.py` 201. PASS.
5. Builder playtest: pending.

