# Setup wizard

`setup_assistant.py` is an interactive setup wizard. It uses only the Python
standard library, so it runs before the virtual environment exists.

```bash
python3 setup_assistant.py            # main menu
python3 setup_assistant.py --setup    # jump straight to Discord setup
python3 setup_assistant.py --self-test  # run the wizard's internal checks
```

Set `NO_COLOR` in the environment to disable ANSI colours.

## Main menu

| Option | What it does |
| --- | --- |
| 1 discord setup | First-time setup (below). |
| 2 web ui | Secret key, public URL and bind address for the [[Web UI]]. |
| 3 tv / live stream | Default stream URL, webhook secret/port and reconnect limits for [[Live TV and Streams]]. |
| 4 spotify import | Optional Spotify API credentials for [[Spotify Import]]. |
| 5 update dependencies | Runs `pip install -r requirements.txt` in the venv. |
| 6 health check | Shows which settings are present, with secrets masked. |

## First-time setup

1. **Guided or quick mode.** Guided explains each Developer Portal step; quick
   only asks for the values.
2. **Values:** bot token (hidden input), your user ID, admin role (name,
   optional role-name fallback, optional role ID), optional quotes channel
   (`skip` disables it) and the server ID. See [[Discord Application Setup]] for
   where to find them.
3. **Invite reminder** with the required permissions.
4. **Recap** with secrets masked. The wizard then writes `.env` with file mode
   `0600`. An existing `.env` is copied to `.env.backup` first, and a
   placeholder-only `.env.example` is created if none exists.
5. **Auto-configuration** for keys that are not already set:
   `WEBUI_ENABLED=true`, a generated `WEBUI_SECRET_KEY`,
   `WEBUI_CLOUDFLARED_AUTO=true` and `SPOTIFY_ENABLED=true`.
6. **Dependencies:** creates `venv/` and installs `requirements.txt`.
7. **screen:** offers to install `screen` (apt, dnf, pacman or Homebrew) and
   start the bot in a detached session named `bot`.
8. **systemd (Linux only):** optionally installs and starts
   `discordmusicbot.service`. See [[Running as a Service]].

> **Review step 5.** `WEBUI_CLOUDFLARED_AUTO=true` publishes the web UI through
> a public Cloudflare quick tunnel. If you do not want that, set
> `WEBUI_CLOUDFLARED_AUTO=false` (or `WEBUI_ENABLED=false`) in `.env`
> afterwards. See [Security Hardening: web UI](Security-Hardening#web-ui).

## Resuming

Progress is saved in `setup.tmp` (private file mode), so an interrupted setup
can be resumed by running the wizard again. The file is removed when setup
finishes. While setup is unfinished it may contain the bot token, so finish or
cancel rather than leaving it around.

## Files written

| File | Purpose |
| --- | --- |
| `.env` | Configuration and secrets (mode `0600`). |
| `.env.backup` | Previous `.env`, if one existed. Contains secrets. |
| `.env.example` | Template with placeholders only. |
| `setup.tmp` | Resumable progress, removed on completion. |
| `venv/` | Python virtual environment. |

All of these are in `.gitignore` except `.env.example`, which holds no real
values.
