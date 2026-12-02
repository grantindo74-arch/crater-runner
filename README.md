# Crater Runner

An original, retro 2D side-scrolling lunar arcade game written in beginner-friendly Python (`pygame-ce`) and compiled to WebAssembly (`pygbag`).

- **Live site (once deployed in Phase 3):** https://grantbuildswithai.com/crater-runner/

## How to Play Locally

1. Create and activate a Python virtual environment (one-time setup):
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```
2. Install the pinned game dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the game:
   ```bash
   python main.py
   ```

## Controls
- **Right Arrow / `D`:** Speed up (boost)
- **Left Arrow / `A`:** Slow down (brake)
- **Up Arrow / `W` (or Mouse Click):** Jump over craters
- **Space / Enter / Click (on Game Over):** Drive again
- **`Esc`:** Quit
