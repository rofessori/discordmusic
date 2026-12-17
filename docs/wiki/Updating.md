# Updating

## Standard update

```bash
cd discordmusic
git pull
source venv/bin/activate
pip install --upgrade -r requirements.txt
sudo systemctl restart discordmusicbot.service   # or: ./stop.sh && ./start.sh
```

Read the [[Changelog]] before updating for anything that needs action.

## Interactive updater

```bash
python3 update.py          # interactive
python3 update.py --check  # report only, change nothing
```

`update.py` uses only the standard library. It:

1. checks the virtual environment and updates dependencies,
2. checks `.env` for required and optional keys (secrets are redacted in its
   output),
3. offers to review web UI settings (`WEBUI_BIND_HOST`, `WEBUI_PUBLIC_URL`) and
   TV settings (`TV_STREAM_URL`),
4. writes changes back to `.env` only after confirmation, with mode `0600` and a
   `.env.bak.<timestamp>` backup.

It never writes sensitive keys (`TV_WEBHOOK_SECRET`, `WEBUI_SECRET_KEY`,
`SPOTIFY_CLIENT_SECRET`); edit those in `.env` directly or use the
[[Setup Wizard]].

The `.env.bak.<timestamp>` backups contain the same secrets as `.env` and are
**not** in `.gitignore`. Delete old ones.

Option 5 of the [[Setup Wizard]] also updates dependencies.

### Known limitations of the health check

- The required-key check looks for the lower-case names `bot_token` and
  `my_guild` (and `admin_user_id`, `quotes_id`). A `.env` written by the setup
  wizard uses the upper-case names, so `update.py` can report them as missing
  even though the bot starts fine. The setup wizard's option 6 health check reads
  the upper-case names.
- Web UI and TV checks only run when `WEBUI_ENABLED` / `TV_ENABLED` are
  explicitly `true` in `.env`, although the bot itself defaults
  `WEBUI_ENABLED` to `true`.
- With `SPOTIFY_ENABLED=true` it reports missing `SPOTIFY_CLIENT_ID` /
  `SPOTIFY_CLIENT_SECRET` as errors, but both are optional.
- A missing `WEBUI_PUBLIC_URL` is reported as a warning even when the quick
  tunnel provides the URL.

## Keeping yt-dlp current

YouTube changes often and old yt-dlp versions stop working. The bot refuses to
start with a yt-dlp older than the minimum built into `main.py`, and with
discord.py older than 2.6.0. If the pinned version in `requirements.txt` falls
behind, upgrading only yt-dlp is usually safe:

```bash
pip install --upgrade yt-dlp yt-dlp-ejs
```

## Optional modules

The web UI and Spotify modules install missing packages with `pip` at startup.
If you prefer to control every package in the venv, install from
`requirements.txt` yourself before starting the bot, or disable those modules.
