# Troubleshooting

Start with the logs. When the bot runs through `start.sh` or the systemd unit
they go to `output.log` in the project directory:

```bash
tail -f output.log
# systemd also keeps a copy:
journalctl -u discordmusicbot.service -f
```

At startup the bot prints a diagnostics report. Lines marked as errors are
blocking and end with `Startup aborted due to blocking configuration errors.`;
warnings let the bot start but usually explain a later failure. Admins can run
`/togglelog debug` for DEBUG logging, and `/status` for a runtime summary.

The quick health check `python3 update.py --check` and option 6 of
`python3 setup_assistant.py` show which settings are present.

---

## Startup

### `Missing required environment variable. Provide one of: BOT_TOKEN, bot_token`

`.env` is missing, is not in the project directory, or the line is empty. Run
the setup wizard or create `.env` next to `main.py`. The same message appears
for `MY_GUILD`.

### `MY_GUILD must be a numeric Discord snowflake.`

An ID was pasted with extra characters (for example a channel mention or a
name). Copy the ID again with Developer Mode enabled. The same applies to
`QUOTES_ID`, `ADMIN_USER_ID` and `ADMIN_ROLE_ID`.

### `BOT_TOKEN format looks unusual. Verify it was copied after the last reset.`

A warning only. If login then fails with an "improper token" error, reset the
token in the Developer Portal and paste the new one.

### `PrivilegedIntentsRequired` / "requesting privileged intents"

The bot asks for the **Message Content** intent. Enable it in the Developer
Portal under **Bot → Privileged Gateway Intents**, then restart.

### `discord.py X has a known Discord voice websocket 4006 bug.`

The venv has discord.py older than 2.6.0. Upgrade:

```bash
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

### `yt-dlp X is too old for reliable YouTube playback.`

Same fix as above. If the pinned version itself is outdated, run
`pip install --upgrade yt-dlp yt-dlp-ejs`.

### `davey is missing. ... Discord voice encryption dependency.`

`davey` provides the voice encryption that current Discord voice servers
require. Reinstall the requirements in the venv the bot actually uses:

```bash
venv/bin/python -m pip install --upgrade -r requirements.txt
```

If pip cannot build it, upgrade pip first (`venv/bin/python -m pip install -U pip`)
and make sure you are on a supported Python version (3.10+) and a 64-bit OS.

### `Cannot write ... at ...` (downloads cache, media cache, playlist storage, ...)

The bot user cannot write to the project directory. Fix ownership
(`sudo chown -R <bot-user>: /path/to/discordmusic`). Under systemd, also check
that `ReadWritePaths=` in the unit points at the project directory.

### `Only N MB free on disk; downloads may fail.`

Free up space or run `/purgecache`. Downloads are refused below 512 MB free;
playback then falls back to streaming where possible.

### `ADMIN_USERNAME is configured but ignored for security.`

Expected if `ADMIN_USERNAME` is set. Use `ADMIN_USER_ID` or `ADMIN_ROLE_ID`
instead and remove the line to silence the warning.

### The bot stops right after another copy starts

On startup the bot stops any older instance whose PID is in `discordmusic.pid`
(`Assimilating old bot instance (PID …)`). Run only one copy per project
directory, for example only the systemd service and not also `start.sh`.

---

## Slash commands

### Commands do not appear in Discord

- Check the log for `Synced N command(s)`. A `Sync error:` line means the bot
  could not register them; the usual causes are a wrong `MY_GUILD` or a bot that
  was invited without the `applications.commands` scope.
- Commands are synced to the guild in `MY_GUILD` only. They do not show up in
  other servers or in DMs.
- Discord clients cache the command list. Restart the Discord client, or wait a
  minute and restart the bot once.
- `/spotify` and `/tv` only exist when their modules are enabled and loaded
  (`SPOTIFY_ENABLED`, `TV_ENABLED`).

### `You do not have permission to use this command.`

The command is admin-only. Check that your user ID is in `ADMIN_USER_ID` or that
you have the role in `ADMIN_ROLE_ID`. `ADMIN_ROLE_NAME` only counts when
`ALLOW_ADMIN_ROLE_NAME=true`.

---

## YouTube / yt-dlp

### `No deno or node executable found in PATH. YouTube extraction may miss formats.`

yt-dlp needs a JavaScript runtime to solve YouTube's player challenges. Install
Deno (or Node.js 20+) **for the user and environment that run the bot**:

```bash
curl -fsSL https://deno.land/install.sh | sh
export PATH="$HOME/.deno/bin:$PATH"
deno --version
```

For systemd, add the directory to the unit and restart:

```ini
Environment=PATH=/home/<user>/.deno/bin:/usr/local/bin:/usr/bin:/bin
```

```bash
sudo systemctl daemon-reload
sudo systemctl restart discordmusicbot.service
```

After the restart the log should show `YouTube JS runtime located at ...`.
Admins also see a hint about this in error replies while no runtime is found.

### `yt-dlp-ejs is missing.`

`yt-dlp-ejs` ships the challenge-solver scripts that yt-dlp runs with Deno or
Node. The bot tries to install it automatically at startup (`yt-dlp-ejs
auto-installed.`). If that fails (no network, read-only venv), install it
manually:

```bash
venv/bin/python -m pip install --upgrade -r requirements.txt
```

### "Sign in to confirm you're not a bot" / HTTP 403 / formats missing

1. Update yt-dlp: `pip install --upgrade yt-dlp yt-dlp-ejs`.
2. Make sure a JavaScript runtime is found (see above).
3. If YouTube still blocks the server's IP, export cookies from a throwaway
   account to a file in the project directory and set
   `YTDLP_COOKIEFILE=cookies.txt`. Read
   [SECURITY-HARDENING.md](SECURITY-HARDENING.md#youtube-cookies-file) first.

### `YouTube says that selected video is unavailable.`

The video is private, deleted, region-locked or age-restricted. For search
requests the bot already tries a few fallback results before giving up. Try a
different search or a direct link.

### `No playable YouTube result was found for that request.`

The search returned nothing usable. Use a more specific title or a direct
YouTube link.

### `Only YouTube URLs or search terms are supported.`

By design: only YouTube links and plain search text are accepted. Links to
other sites and local or private-network addresses are rejected.

### `Playback was refused because of a cache or disk limit`

The 20 GB cache cap or the 512 MB free-space floor was hit. Run `/cachestatus`
and `/purgecache`, or switch to stream-only mode with `/toggledownload`.

---

## Voice and audio

### `ffmpeg executable not found in PATH. Audio playback will fail until it is installed.`

Install ffmpeg (`sudo apt install ffmpeg`, `brew install ffmpeg`) and make sure
its directory is in the `PATH` of the bot process (for systemd, in the unit's
`Environment=PATH=` line).

### The bot joins but plays nothing / `OpusNotLoaded`

discord.py needs the `libopus` shared library. Install it
(`sudo apt install libopus0`, `sudo dnf install opus`, `brew install opus`) and
restart.

### The bot joins and immediately leaves (websocket close code 4006)

Old discord.py voice handshake. Upgrade the requirements as described under
"known Discord voice websocket 4006 bug" above.

### `PyNaCl` errors when connecting to voice

Voice needs PyNaCl, which is installed by `discord.py[voice]` and
`requirements.txt`. Reinstall the requirements in the bot's venv. If the bot was
started with the system Python instead of `venv/bin/python`, fix the start
command.

### Playback works but stutters or stops mid-song

- In stream-only mode playback depends on the remote stream; switch back to
  download mode with `/toggledownload`.
- Check CPU and network on the host. `/status play` shows codec, bitrate and
  cache state for the current track.

### Controls say I am not in the voice channel

Playback controls require you to be in the same voice channel as the bot unless
you are an admin.

---

## Web UI

### `The web UI is warming up — the Cloudflare tunnel URL is not ready yet.`

The quick tunnel takes a few seconds to start. Try `/webui` again. If it never
becomes ready, look for these log lines:

- `[webui] cloudflared not available and auto-download failed.` Install
  cloudflared from your package manager or set `WEBUI_PUBLIC_URL`.
- `[webui] cloudflared auto-download not supported for <os>/<arch>` Same fix.
- `[webui] Failed to launch cloudflared:` The binary in `bin/` may be broken;
  delete `bin/cloudflared` and restart.

### `The web UI is running but no public URL is configured.`

`WEBUI_CLOUDFLARED_AUTO=false` and `WEBUI_PUBLIC_URL` is empty. Set one of them.

### `The web UI is not enabled.`

`WEBUI_ENABLED` is false, or the module failed to load. Check for
`WEBUI_ENABLED=true but webui module not found` or
`[webui] Auto-install failed. Run manually: pip install ...` in the log and
install the packages by hand.

### Port already in use

The bot handles this itself:

- `[webui] Assimilating old bot instance on port 8765` An older copy of this bot
  held the port and was stopped.
- `[webui] Port 8765 taken by unrelated process (PID …), looking for an alternative`
  then `[webui] Using fallback port 8766` Another program holds the port; the
  next free port is used. (If the TV webhook is enabled, it also defaults to
  8766; change `WEBUI_PORT` or `TV_WEBHOOK_PORT` so they do not collide.)
- `[webui] Server could not bind to port …` Nothing free was found. Free the port
  (`lsof -i :8765` or `ss -ltnp | grep 8765`) or set `WEBUI_PORT`.

### The page says the session expired or the IP does not match

Sessions expire after 2 minutes without activity and are tied to the first IP
that used them. Run `/webui` again for a new link. Switching networks (Wi-Fi to
mobile data) changes your IP and ends the session.

---

## TV / live stream

### `TV webhook server failed to start on 127.0.0.1:8766: ...`

Another program (often the web UI on its fallback port) uses the port. Set
`TV_WEBHOOK_PORT` to a free port of 1024 or higher. The bot keeps running
without the webhook.

### The webhook returns `401 unauthorized`

The secret does not match `TV_WEBHOOK_SECRET`. Send it as
`Authorization: Bearer <secret>`.

### The webhook returns `403 forbidden host`

The webhook is bound to loopback and the request's `Host` header is not
`127.0.0.1`, `::1` or `localhost`. Call it as `http://127.0.0.1:8766/...`. If
you really need remote access, see
[SECURITY-HARDENING.md](SECURITY-HARDENING.md#tv-webhook).

### `TV stream lost connection after N reconnect attempt(s).`

The stream failed more than `TV_MAX_RESTARTS` times within
`TV_RESTART_WINDOW_SECONDS`. The URL has probably expired; get a fresh one and
use `/tv update <url>` or `/tv start <url>`.

### `Music is currently playing. Use /stop to clear playback first.`

Music and the TV stream share the voice connection. Stop music first.

---

## Spotify import

### `That doesn't look like a Spotify playlist URL.`

Use a playlist link such as `https://open.spotify.com/playlist/...`, a
`spotify:playlist:...` URI or the bare ID. Albums and tracks are not supported.

### Import finds no tracks

The playlist must be public. If page scraping fails, setting
`SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET` enables the official API as a
fallback. Check the log for `Spotify module: required packages still missing`
and install the listed packages if needed.

---

## Quotes

### `quotes.txt is empty. Run /backup_teekkari_quotes to seed it.`

Set `QUOTES_ID` to the quotes channel and run `/backup_teekkari_quotes` once.
`quotes.txt` is created in the bot's working directory, so start the bot from
the project directory (systemd's `WorkingDirectory=` does this).

---

## Still stuck?

Open an issue with the bot version (`git rev-parse --short HEAD`), your OS,
Python version, and the relevant log lines. Remove tokens, cookies, server IDs
and user IDs from logs before posting. Security problems go through
[SECURITY.md](../SECURITY.md), not public issues.
