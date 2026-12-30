---
name: stretch-quest
description: Start, check status, stop, or configure a lightweight floating stretch-break timer with a comic-book checklist popup (Korean, English, Japanese). Powered by Lainholic/stretch-quest (Python 3.10+, PySide6). Use when the user asks to launch the break timer, take a stretch break, change the timer language or interval, or check break status.
---

# stretch-quest (Floating Stretch Break Timer)

A lightweight agent skill wrapper for [**Lainholic/stretch-quest**](https://github.com/Lainholic/stretch-quest), a desktop app that keeps users from sitting nonstop during long coding sessions. It runs an always-on-top countdown widget and, every 45 minutes by default, pops up a comic-book checklist with three quick movements (neck tilt, overhead stretch, drink water and rest eyes).

## Companion Repository
- **Repository**: https://github.com/Lainholic/stretch-quest
- **Runtime**: Python 3.10+ and full `PySide6` (QtWebEngine included; `PySide6-Essentials` alone is not enough).
- **Requires**: A desktop display session. It will not run in headless servers, CI, or SSH sessions without a display.

## Workflow (Agent Procedure)

All commands use `<tool-root>` for the folder where the user cloned the repository.

### Step 1: Install and Self-Check
```bash
git clone https://github.com/Lainholic/stretch-quest.git
pip install -r <tool-root>/requirements.txt
python <tool-root>/app/main.py --self-check
```
- If `--self-check` fails, report the exact error and stop. Do not install alternative GUI packages on your own.

### Step 2: Start the Timer (Detached Mode for Agents)
```bash
python <tool-root>/app/main.py --detach
python <tool-root>/app/main.py --detach --interval 45 --lang en   # lang: auto | ko | en | ja
```
- Use `--detach` so the agent session is not blocked by the GUI process.
- `--interval` and `--lang` passed on the command line apply to that launch.

### Step 3: Status, Stop, Preview
```bash
python <tool-root>/app/main.py --status     # JSON; returns {"running": false} when stopped
python <tool-root>/app/main.py --stop
python <tool-root>/app/main.py --demo-lock  # show the stretch checklist popup immediately
```
- Always run `--status` before starting a second instance and before reporting that the timer is running.

### Step 4: Report Honestly
- Report the actual JSON from `--status`, not an assumed state.
- Settings and stats (daily break count, streak) are stored only in `~/.stretch_quest/config.json` on the local machine.
- On Windows, `scripts/run.bat` launches the app without a console window.

## Boundaries
- The popup is a reminder with a checklist. It does not use a webcam and does not verify that the user actually stretched.
- Idle auto-pause (5+ minutes without input) uses the Windows `GetLastInputInfo` API and is Windows-only.
- The user can snooze 5 minutes, skip, or close with `ESC`. Never describe it as a forced lock screen.
