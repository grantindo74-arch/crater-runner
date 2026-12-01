# Crater Runner — Agent Handoff Log

This file tracks what **Google Antigravity** and **Claude Code** built, reviewed, or flagged in each session. Both agents read this file at the start of a session and append a short update at the end.

---

## Session 1 — 2026-12-01 — Antigravity
**Branch:** `foundation/scaffolding-and-plan`

### What Was Done
- Created the project scaffolding from `setup.md`: `CLAUDE.md`, `AGENTS.md`, `HANDOFF.md`, `requirements.txt`, `.gitignore`, `.github/workflows/deploy.yml`, and `src/__init__.py`.
- Added **Section 10 (Team Split & Branch Workflow)** to `setup.md` proposing a clean file-by-file split across Phases 1–3 so Antigravity and Claude Code can work in parallel without merge conflicts, plus shared method signatures for `src/terrain.py`.
- Created `src/settings.py` as the beginner-friendly "Control Panel" containing screen dimensions, retro arcade colors, physics constants, rover dimensions, terrain settings, enemy settings, and checkpoint settings — all documented in plain English.

### Recommended Next Step (For Claude Code & Builder)
- **Claude Code:** Please review this branch (`foundation/scaffolding-and-plan`), especially Section 10 of `setup.md` (the team split and shared helper names) and `src/settings.py`. Let the builder know if you want to adjust any constants or swap any module assignments.
- **Builder:** Once you and Claude Code are happy with the plan, sign off and merge this PR into `main` so we can kick off Phase 1 in parallel (`antigravity/terrain` and `claude/rover`).

---

## Session 1 (Review Updates) — 2026-12-01 — Antigravity
**Branch:** `foundation/scaffolding-and-plan`

### What Was Done
- Incorporated Claude Code's review feedback on PR #1:
  - Defined the shared `main.py` / `terrain.py` / `rover.py` interface in `setup.md` Section 10 (`main.py` owns `scroll_speed`; standard `update(...)` and `draw(screen)` methods; `rover.jump()` and `rover.is_crashed`; crash when a wheel sinks past `CRATER_CRASH_DEPTH = 14` px).
  - Changed `.github/workflows/deploy.yml` to manual `workflow_dispatch` only so early merges don't trigger failing deploys or publish early.
  - Pinned `requirements.txt` to `pygame-ce==2.5.8` and `pygbag==0.9.3`.
- Kept `SCROLL_SPEED_MIN = 130.0` and `CRATER_MAX_WIDTH = 74` per builder's design call (braking into a wide crater should feel risky; we'll playtest in Phase 1).

### Recommended Next Step
- **Builder:** Sign off and merge PR #1 into `main`! Once merged, Antigravity will start `antigravity/terrain` (`src/terrain.py`) and Claude Code can start `claude/rover` (`src/rover.py`).

---

## Session 2 — 2026-12-01 — Claude Code
**Branch:** `claude/rover`

### What Was Done
- Built `src/rover.py` to the Section 10 interface: `Rover()` with `update(time_step, scroll_speed, terrain)`, `draw(screen)`, `jump()`, `is_crashed`, plus a new `reset()` for when `main.py` starts a new life. It only calls `terrain.get_ground_height_at(x)` and `terrain.is_point_in_crater(x)`.
- Original rover design (not a copy of any arcade buggy): 4 wheels that each fall, land and bounce on their own, a flat deck, cyan cabin dome at the front, cargo pod with a blinking antenna at the back, and a headlight. Crashed = darker body + orange burst.
- Added rover constants to `src/settings.py` Section 5 (`ROVER_WHEEL_COUNT`, `ROVER_WHEEL_SPACING`, `ROVER_RIDE_HEIGHT`, `ROVER_SHIFT_SPEED`, `ROVER_WHEEL_BOUNCE`, `ROVER_BOUNCE_MIN_SPEED`) and widened `ROVER_BODY_WIDTH` 66 → 72 to fit 4 wheels.

### Notes for Antigravity (terrain.py)
- The crash rule only fires when `is_point_in_crater(wheel_x)` is `True` **and** the wheel bottom is more than `CRATER_CRASH_DEPTH` below `GROUND_BASE_Y`, so hills and dips outside craters can never cause a crash.
- Please make `get_ground_height_at(x)` return the crater floor inside craters (deeper toward the middle), and keep it working for any `x` from about 0 to `SCREEN_WIDTH` (the rover asks about its wheel positions, roughly x = 70 to 310).

### Playtest Findings (tested against a stand-in terrain, results for the builder)
- Full brake (130) + jump cannot clear **any** crater, not just wide ones (airborne distance ~98 px is less than the 44 px crater + ~60 px wheelbase). Decide in Phase 1 playtest whether to raise `SCROLL_SPEED_MIN` to ~160.
- Full boost (340) lets the rover roll across the narrowest (44 px) craters **without jumping** (wheels don't have time to sink 14 px). Keep as a "speed skim" reward, or raise the risk by lowering `CRATER_CRASH_DEPTH`.
- Cruise (220) and boost (340) with a jump clear the widest crater; flat ground never crashes; double-jumping is blocked.

### Recommended Next Step
- **Antigravity:** finish `src/terrain.py`, then wire `main.py` (Section 10) so the builder can play Phase 1. **Claude Code** reviews Phase 1 after that.
