# Troubleshooting

Start with the logs. Under `start.sh` or the systemd unit they go to
`output.log` in the project directory:

```bash
tail -f output.log
journalctl -u discordmusicbot.service -f   # systemd
```

At startup the bot prints a diagnostics report. Errors are blocking and end with
`Startup aborted due to blocking configuration errors.`; warnings let it start
but often explain a later failure. Admins can use `/togglelog debug` for DEBUG
logging and `/status` for a runtime summary. Option 6 of
`python3 setup_assistant.py` shows which settings are present.

## Startup

| Message | Cause and fix |
| --- | --- |
| `Missing required environment variable. Provide one of: BOT_TOKEN, bot_token` | `.env` is missing, not next to `main.py`, or the line is empty. Same for `MY_GUILD`. Run the [[Setup Wizard]]. |
| `MY_GUILD must be a numeric Discord snowflake.` | The ID has extra characters. Copy it again with Developer Mode. Same for `QUOTES_ID`, `ADMIN_USER_ID`, `ADMIN_ROLE_ID`. |
| `BOT_TOKEN format looks unusual. ...` | Warning only. If login then fails with "improper token", reset the token and paste the new one. |
| `PrivilegedIntentsRequired` | Enable **Message Content Intent** under Bot → Privileged Gateway Intents. |
| `discord.py X has a known Discord voice websocket 4006 bug.` | discord.py < 2.6.0 in the venv. `pip install --upgrade -r requirements.txt`. |
| `yt-dlp X is too old for reliable YouTube playback.` | As above; if the pin itself is old, `pip install --upgrade yt-dlp yt-dlp-ejs`. |
| `davey is missing. ...` | Voice encryption dependency. `venv/bin/python -m pip install --upgrade -r requirements.txt`; upgrade pip first if it fails to build. Needs Python 3.10+ on a 64-bit OS. |
| `Cannot write ... at ...` | The bot user cannot write the project directory. Fix ownership; under systemd check `ReadWritePaths=`. |
| `Only N MB free on disk; downloads may fail.` | Free space or run `/purgecache`. Below 512 MB downloads are refused. |
| `ADMIN_USERNAME is configured but ignored for security.` | Expected. Use `ADMIN_USER_ID` / `ADMIN_ROLE_ID` and remove the line. |
| Bot stops right after another copy starts | Only one copy per directory: the newer one stops the PID in `discordmusic.pid` (`Assimilating old bot instance ...`). Use one supervisor only. |

## Slash commands

**Commands do not appear.**

- Look for `Synced N command(s)` in the log. A `Sync error:` usually means a
  wrong `MY_GUILD` or an invite without the `applications.commands` scope.
- Commands exist only in the `MY_GUILD` server, not in other servers or DMs.
- Discord caches the command list; restart the Discord client.
- `/spotify` and `/tv` exist only when their modules are enabled and loaded.

**`You do not have permission to use this command.`** The command is admin
only. Check `ADMIN_USER_ID` / `ADMIN_ROLE_ID`. `ADMIN_ROLE_NAME` counts only with
`ALLOW_ADMIN_ROLE_NAME=true`.

## YouTube / yt-dlp

**`No deno or node executable found in PATH. YouTube extraction may miss formats.`**
Install Deno or Node.js 20+ for the user that runs the bot. Under systemd, add
its directory to the unit and restart:

```ini
Environment=PATH=/home/<user>/.deno/bin:/usr/local/bin:/usr/bin:/bin
```

```bash
sudo systemctl daemon-reload
sudo systemctl restart discordmusicbot.service
```

The log should then show `YouTube JS runtime located at ...`.

**`yt-dlp-ejs is missing.`** The bot tries to install it at startup. If that
fails, `venv/bin/python -m pip install --upgrade -r requirements.txt`.

**"Sign in to confirm you're not a bot" / HTTP 403 / missing formats.**

1. `pip install --upgrade yt-dlp yt-dlp-ejs`
2. Make sure a JavaScript runtime is found.
3. As a last resort, use a cookies file from a throwaway account
   (`YTDLP_COOKIEFILE`); read [Security Hardening: YouTube cookies](Security-Hardening#youtube-cookies-file)
   first.

| Message | Meaning |
| --- | --- |
| `YouTube says that selected video is unavailable.` | Private, deleted, region-locked or age-restricted. Try another result or a direct link. |
| `No playable YouTube result was found for that request.` | Use a more specific search or a direct link. |
| `Only YouTube URLs or search terms are supported.` | By design. Other sites and local/private addresses are rejected. |
| `Playback was refused because of a cache or disk limit` | 20 GB cache cap or 512 MB free-space floor. `/cachestatus`, `/purgecache`, or `/toggledownload` for stream-only. |

## Voice and audio

| Symptom | Fix |
| --- | --- |
| `ffmpeg executable not found in PATH. ...` | Install ffmpeg and make sure it is on the bot process's `PATH` (systemd: `Environment=PATH=`). |
| Joins but plays nothing / `OpusNotLoaded` | Install libopus (`libopus0`, `opus`) and restart. |
| Joins and leaves at once (close code 4006) | Old discord.py; upgrade requirements. |
| `PyNaCl` errors | Reinstall requirements in the venv; make sure the bot runs with `venv/bin/python`. |
| Stutters or stops mid-song | In stream-only mode switch back with `/toggledownload`; check host CPU/network; `/status play` shows codec and cache state. |
| "Not in the voice channel" | Playback controls require the bot's voice channel unless you are an admin. |

## Web UI

| Message | Fix |
| --- | --- |
| `The web UI is warming up — the Cloudflare tunnel URL is not ready yet.` | Try `/webui` again in a few seconds. If it never becomes ready, check for the cloudflared lines below. |
| `[webui] cloudflared not available and auto-download failed.` / `auto-download not supported for <os>/<arch>` | Install cloudflared from a package manager or set `WEBUI_PUBLIC_URL`. |
| `[webui] Failed to launch cloudflared:` | Delete `bin/cloudflared` and restart. |
| `The web UI is running but no public URL is configured.` | Set `WEBUI_PUBLIC_URL` or enable the quick tunnel. |
| `The web UI is not enabled.` | `WEBUI_ENABLED` is false or the module failed to load (`webui module not found`, `Auto-install failed`). Install the packages by hand. |
| `[webui] Port 8765 taken by unrelated process ...` / `Using fallback port 8766` | Another program holds the port. If the TV webhook is enabled, set `WEBUI_PORT` or `TV_WEBHOOK_PORT` so they do not both use 8766. |
| `[webui] Server could not bind to port …` | Free the port (`lsof -i :8765`, `ss -ltnp`) or set `WEBUI_PORT`. |
| Session expired / IP does not match | Sessions expire after 2 idle minutes and are tied to the first IP. Run `/webui` again. |

## Live TV / streams

| Message | Fix |
| --- | --- |
| `TV webhook server failed to start on 127.0.0.1:8766: ...` | Port in use (often the web UI's fallback port). Set `TV_WEBHOOK_PORT` to a free port ≥ 1024. The bot keeps running without the webhook. |
| `401 unauthorized` | Wrong secret. Send `Authorization: Bearer <secret>`. |
| `403 forbidden host` | Call it as `http://127.0.0.1:8766/...`. For remote access see [Security Hardening: TV webhook](Security-Hardening#tv-webhook). |
| `TV stream lost connection after N reconnect attempt(s).` | The URL probably expired. `/tv update <url>` or `/tv start <url>`. |
| `Music is currently playing. Use /stop to clear playback first.` | Music and streams share the voice connection. |

## Spotify import

| Message | Fix |
| --- | --- |
| `That doesn't look like a Spotify playlist URL.` | Use a playlist link, `spotify:playlist:...` URI or bare ID. Albums and tracks are not supported. |
| Import finds no tracks | The playlist must be public. Optionally set `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET`. Check for `required packages still missing`. |

## Quotes

`quotes.txt is empty. Run /backup_teekkari_quotes to seed it.`: set
`QUOTES_ID` and run the backup once. Start the bot from the project directory,
since `quotes.txt` is relative to the working directory.

## Still stuck?

[Open an issue](https://github.com/rofessori/discordmusic/issues) with the
commit (`git rev-parse --short HEAD`), OS, Python version and the relevant log
lines. Remove tokens, cookies, server IDs and user IDs first. Security problems
go through the [security policy](https://github.com/rofessori/discordmusic/blob/main/SECURITY.md),
not public issues.
