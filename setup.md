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