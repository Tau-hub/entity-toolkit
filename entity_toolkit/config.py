"""User settings, stored in ``data/config.json`` (created on first run, editable from the setup page)."""
import json

from . import paths

DEFAULTS = {
    "player": "",                 # your in-game name, as shown on the scoreboard (needed to tick "Me" on NightLight)
    "capture_key": "alt+numpad7",  # one key does everything: players menu -> perks + map, scoreboard -> NightLight upload
    "clear_key": "alt+numpad8",    # removes the perk overlay
    "auto": True,                 # automatic mode (the default): Tab reads the players menu and the scoreboard is sent by itself. False = hotkey mode: only the capture key triggers a reading (it keeps working in both modes)
    "overlay": True,              # draw the allies' perks over the game's survivor list
    "perk_hover": True,           # show a perk's text when the mouse is over its icon (the game frees the cursor when you are hooked or dead)
    "sounds": True,               # small "ok" / "not ok" sounds
    "map_badge": True,            # once the map of the match is read, a small box keeps it at the top left of the game
    "notice": True,               # short messages over the game: what was recognised, "Uploading..." (leave the scoreboard at once), "Uploaded", errors
    "upload": True,               # send the scoreboard to NightLight when you press the key on it
    "fix_unknown": True,          # after an upload, fill in what NightLight did not recognise: the character (read on your screenshot) and the disconnect flag
    "dry_run": False,             # True: save the scoreboard locally but never send it
    "window": True,               # show the pages in the Entity Toolkit window (False: in the default browser)
    "game_close": "tray",         # when the game is closed: "tray" (the window closes, the toolkit stays in the notification area), "quit" (stop the toolkit) or "keep" (leave everything as it is)
    "close_action": "ask",        # closing the window: "ask", "tray" (keep running in the notification area) or "quit" (stop the toolkit)
    "window_geometry": None,      # where the window was left: [x, y, width, height]
    "open_browser": True,         # open the Live page in your default browser when the toolkit starts (so: when the game starts, with autostart)
    "layout": "columns",          # live page layout: "columns" or "list"
    "auto_update_days": 7,        # refresh the database by itself every N days (0 = never)
    "last_update": 0,             # when the whole database was last refreshed (set by the update)
    "setup_done": None,           # first-launch setup finished (None = decide from the data: database present and name set)
    "keep_captures": 100,         # keep the last N screenshots taken with the key (0 = none), the oldest are deleted
    "tray": True,                 # icon in the Windows notification area while the toolkit runs (open the pages, quit)
    "update_install": "ask",      # a newer Entity Toolkit exists: "ask" (offer to install it), "auto" (install it when the game is not running) or "never" (only tell)
    "first_download": True,       # download the database by itself at the very first start, when this copy ships without one
    "update_on_patch": True,      # at start then every hour: a new game patch refreshes the database; what its notes announce and is missing is tried again
    "db_hotfix": 0,               # date of the balance update (no version number) the database was last refreshed after (set by the update)
    "patch_notice": True,         # say when a new game patch updates the database: Windows notification and a line under the page buttons
    "db_missing": [],             # announced by the patch notes but not in the database yet (set by the update, tried again)
    "db_missing_tried": 0,        # when that was last looked at
    "db_patch": "",               # the game patch the database was last fully refreshed for (set by the update)
    "check_version": True,        # once a day, look on GitHub whether a newer Entity Toolkit exists (reads one public file, sends nothing)
    "shrine": True,               # show this week's Shrine of Secrets and flag the perks you do not have (reads NightLight's public list, sends nothing)
    "port": 8765,
}


def load():
    try:
        return {**DEFAULTS, **json.loads(paths.CONFIG.read_text(encoding="utf8"))}
    except Exception:
        return dict(DEFAULTS)


def save(cfg):
    paths.ensure()
    clean = {k: v for k, v in cfg.items() if k in DEFAULTS}
    paths.CONFIG.write_text(json.dumps(clean, indent=1, ensure_ascii=False), encoding="utf8")
    return clean
