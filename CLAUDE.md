# Instructions for Claude Code

Welcome to **Crater Runner**! Before doing any work in this repository:

1. **Read `setup.md`** — it is the single source of truth for the architecture, coding style, `pygbag` web-compatibility rules, and the team split between Claude Code and Google Antigravity.
2. **Pull latest and read `HANDOFF.md`** — check what Antigravity (or you) built, changed, or flagged in the last session.
3. **Follow the beginner-friendly Python rules in `setup.md` Section 1:**
   - Plain-English variable and function names (no cryptic abbreviations).
   - Docstrings on every file and function, plus plain-English inline comments explaining *why* math or rules work.
   - Keep every Python file small (~150–200 lines max) and store tunable constants in `src/settings.py`.
   - Zero external image or audio files — draw everything with `pygame.draw` and synthesize audio in Python.
4. **Use a separate branch (`claude/<task-name>`)** for each task so we avoid merge conflicts with Antigravity.
5. **Before finishing any session:** Update `HANDOFF.md` with the date, `Claude Code`, a 3-bullet plain-English summary of what you did, and the recommended next step, then commit and push.
