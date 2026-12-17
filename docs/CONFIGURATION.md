# Configuration

The bot reads its configuration from environment variables. On startup `main.py`
loads `.env` from the project directory (the folder that contains `main.py`), so
the usual setup is a `.env` file next to `main.py`. Variables that are already
set in the process environment (for example by systemd) are not overwritten by
`.env`.

The setup wizard (`python3 setup_assistant.py`) writes the core values for you.
Everything below can also be edited by hand.

## Value rules

- **Booleans** (`env_flag`): `1`, `true`, `yes`, `on` (any case) mean *on*.
  Anything else, including an empty value, means *off*. If the variable is not
  set at all, the default in the table applies.
  - Exception: `WEBUI_CLOUDFLARED_AUTO` is *on* unless it is `0`, `false` or `no`.
- **Integers** (`env_int`): an empty value means "use the default". A value that
  is not a number, or is below the minimum, stops the bot at startup with a
  message such as `TV_WEBHOOK_PORT must be at least 1024.`
- **Discord IDs** (`MY_GUILD`, `QUOTES_ID`, `ADMIN_USER_ID`, `ADMIN_ROLE_ID`)
  must be numeric. A non-numeric value stops the bot with
  `<NAME> must be a numeric Discord snowflake.`
- For string values, an empty value counts as "not set".
- A few legacy lower-case names are still accepted as aliases (shown in the
  tables). Prefer the upper-case names.

## Core (required)

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `BOT_TOKEN` (alias `bot_token`) | string | — (**required**) | Discord bot token from the Developer Portal. The bot refuses to start without it and warns if the format looks unusual. |
| `MY_GUILD` (alias `my_guild`) | Discord ID | — (**required**) | The server (guild) the bot runs in. Slash commands are synced to this guild only. |
| `QUOTES_ID` (alias `quotes_id`) | Discord ID | `0` | Channel used by `/backup_teekkari_quotes`. `0` disables the quotes channel. |

## Admin access

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `ADMIN_USER_ID` (alias `admin_user_id`) | Discord ID | unset | One Discord user who always has admin rights in the bot. Recommended. |
| `ADMIN_ROLE_ID` (alias `admin_role_id`) | Discord ID | unset | Members with this role are bot admins. Recommended for groups of admins. |
| `ADMIN_ROLE_NAME` (alias `admin_role_name`) | string | `Bottiadmin` | Role *name* that grants admin, **only** when `ALLOW_ADMIN_ROLE_NAME=true`. |
| `ALLOW_ADMIN_ROLE_NAME` | boolean | `false` | Enables the role-name check above. Role names can be created or renamed by anyone with Manage Roles, so this is meant for development; the bot logs a warning when it is on. |
| `ADMIN_USERNAME` (alias `admin_username`) | string | unset | **Ignored** for access control (usernames can change). If set, the bot logs a warning. The setup wizard only uses it as a label in its recap. |

See [SECURITY-HARDENING.md](SECURITY-HARDENING.md#admin-access) for advice on
choosing admins.

## Playback, downloads and cache

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `DOWNLOAD_DELETE_DELAY_SECONDS` (alias `download_delete_delay_seconds`) | integer, 0–86400 | `600` | How long a downloaded file is kept after it has played before delayed cleanup deletes it. Admins can change it at runtime with `/setdeletetime`. |
| `YTDLP_COOKIEFILE` (alias `ytdlp_cookiefile`) | path | unset | Netscape-format cookies file passed to yt-dlp. A relative path is resolved against the project directory. Use only when YouTube blocks the server; see [SECURITY-HARDENING.md](SECURITY-HARDENING.md#youtube-cookies-file). |
| `YTDLP_NO_CHECK_CERTIFICATE` | boolean | `false` | Disables TLS certificate checks in yt-dlp. Debug only; keep `false` in production. |
| `MAX_PLAYLIST_TRACKS` | integer, ≥ 1 | `100` | Maximum tracks taken from one YouTube playlist link, and per guided `/playlist new` session. |
| `MAX_URLS_PER_MESSAGE` | integer, ≥ 1 | `10` | Maximum YouTube links accepted from one chat message during guided `/playlist new`. |
| `PLAYLIST_PREDOWNLOAD_ENABLED` | boolean | `false` | Enables the admin-only `/playlist predownload` command, which permanently caches a playlist's audio in `cache/`. |

Fixed limits that are not configurable through the environment (they live in
`main.py`): starting volume 20 %, normal volume cap 50 %, hard cache cap 20 GB,
bounded playlist cache of 15 tracks / 3 GB, favorites cache cap 6 GiB, minimum
free disk space for downloads 512 MB, maximum non-admin queue length 50.

## Web UI

The web UI is a FastAPI app served by uvicorn inside the bot process. See
[FEATURES.md](FEATURES.md#web-ui) for what it does.

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `WEBUI_ENABLED` | boolean | `true` | Starts the web UI and registers `/webui`. Missing `fastapi`/`uvicorn` packages are installed automatically into the running Python environment. Set to `false` to turn the web UI off completely. |
| `WEBUI_BIND_HOST` | string | `127.0.0.1` | Address the HTTP server listens on. Keep the loopback default unless you have a reason not to; see [SECURITY-HARDENING.md](SECURITY-HARDENING.md#web-ui). |
| `WEBUI_PORT` | integer | `8765` | Preferred port. If it is held by an older copy of this bot, that process is stopped; if it is held by something else, the next free port up to `+5` is used. |
| `WEBUI_SECRET_KEY` | string | auto-generated | Admin bearer token for the web UI API. If unset, a random key is generated and written to `.env` (file mode `0600`) on first start. Treat it like a password. |
| `WEBUI_CLOUDFLARED_AUTO` | boolean (see note above) | `true` | Starts a Cloudflare *quick tunnel* (`cloudflared tunnel --url http://127.0.0.1:<port>`) so `/webui` links work from anywhere. `cloudflared` is taken from `PATH`, then `bin/cloudflared`, otherwise downloaded from Cloudflare's GitHub releases into `bin/`. The tunnel URL is saved to `cloudflare_tunnel_url.json`. Set to `false` to disable. |
| `WEBUI_PUBLIC_URL` | URL | unset | Base URL used in `/webui` links when no quick-tunnel URL is known (for example your own reverse proxy or named tunnel). When a quick tunnel is running, its URL is preferred, so set `WEBUI_CLOUDFLARED_AUTO=false` if you want this URL to be used. |

## Spotify import

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `SPOTIFY_ENABLED` | boolean | `true` | Registers `/spotify import` and `/spotify status`. Missing optional packages (`ytmusicapi`, `rapidfuzz`, `spotipy`) are installed automatically. Playlists are read from the public `open.spotify.com` page; no API keys are needed. |
| `SPOTIFY_CLIENT_ID` | string | unset | Optional. With `SPOTIFY_CLIENT_SECRET`, enables the official Spotify Web API as a fallback when page scraping fails. |
| `SPOTIFY_CLIENT_SECRET` | string | unset | Optional secret for the fallback above. |

## Quote guesser

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `QUOTE_GUESSER_ENABLED` | boolean | `false` | Enables the daily "who said it?" game in the web UI. Needs `WEBUI_ENABLED=true` and attributed lines in `quotes.txt` (lines ending in ` - Author`). Scores are stored in `quote_guesser_data.json`. |

## Live TV / stream module

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `TV_ENABLED` | boolean | `false` | Loads the stream module and registers the admin-only `/tv` commands. |
| `TV_STREAM_URL` | URL | unset | Default stream for `/tv start` when no URL is given. |
| `TV_MAX_RESTARTS` | integer, ≥ 1 | `3` | How many automatic reconnects are attempted within one restart window before the bot gives up and reports it in chat. |
| `TV_RESTART_WINDOW_SECONDS` | integer, ≥ 10 | `60` | Length of the restart window used by the watchdog. |
| `TV_WEBHOOK_SECRET` | string | unset | Enables the URL-refresh webhook. If unset, no webhook server is started. Use a long random value. |
| `TV_WEBHOOK_PORT` | integer, ≥ 1024 | `8766` | Port for the webhook server. |
| `TV_WEBHOOK_BIND` | string | `127.0.0.1` | Address the webhook server listens on. Loopback values are `127.0.0.1`, `::1` and `localhost`. Only change this if the webhook must be reachable from another machine **and** it sits behind TLS or a firewall. |

### TV webhook request format

When `TV_ENABLED=true` and `TV_WEBHOOK_SECRET` is set, a small HTTP server
starts on `TV_WEBHOOK_BIND:TV_WEBHOOK_PORT` with two routes:

| Route | Purpose |
| --- | --- |
| `GET /tv/status` | Returns `tv-webhook ok`. No authentication. |
| `POST /tv/update` | Replaces the current stream URL. If a stream is playing it is restarted with the new URL and the channel gets a short notice. |

`POST /tv/update` expects:

```http
POST /tv/update HTTP/1.1
Host: 127.0.0.1:8766
Authorization: Bearer <TV_WEBHOOK_SECRET>
Content-Type: application/json

{"url": "https://example.com/live/stream.m3u8"}
```

- Send the secret in the `Authorization: Bearer …` header. A `"secret"` field in
  the JSON body is still accepted when the header is missing, but it is
  deprecated and will be removed.
- `url` must start with `https://` or `rtmp://`.
- Bodies over 8 KB are rejected (`413`).
- While bound to loopback, requests whose `Host` header is not `127.0.0.1`,
  `::1` or `localhost` are rejected with `403` (DNS-rebinding protection).
- Responses: `200 ok`, `400 bad json` / `url must be https or rtmp`,
  `401 unauthorized`, `403 forbidden host`, `413 body too large`.

Example:

```bash
curl -sS -X POST http://127.0.0.1:8766/tv/update \
  -H "Authorization: Bearer $TV_WEBHOOK_SECRET" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com/live/stream.m3u8"}'
```

## Setup wizard

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `NO_COLOR` | any | unset | If set, `setup_assistant.py` prints without ANSI colours. |

## Example `.env`

```dotenv
# --- required ---
BOT_TOKEN=replace_with_your_discord_bot_token
MY_GUILD=000000000000000000

# --- admin ---
ADMIN_USER_ID=000000000000000000
ADMIN_ROLE_ID=
ALLOW_ADMIN_ROLE_NAME=false

# --- optional features ---
QUOTES_ID=0
WEBUI_ENABLED=true
WEBUI_BIND_HOST=127.0.0.1
WEBUI_CLOUDFLARED_AUTO=true
SPOTIFY_ENABLED=true
TV_ENABLED=false

# --- tuning ---
DOWNLOAD_DELETE_DELAY_SECONDS=600
MAX_PLAYLIST_TRACKS=100
MAX_URLS_PER_MESSAGE=10
YTDLP_NO_CHECK_CERTIFICATE=false
```

## Runtime files

The bot writes its state into the project directory. None of these should be
committed; most are already in `.gitignore`.

| Path | Contents |
| --- | --- |
| `.env`, `.env.backup` | Configuration and secrets. `.env.backup` is written by the setup wizard before it replaces `.env`. |
| `.env.bak.<timestamp>` | Backup written by `update.py` before it edits `.env`. Contains secrets; delete old copies. |
| `setup.tmp` | Resumable setup wizard progress. May contain the bot token until setup finishes. |
| `cache/` | Downloaded audio. |
| `downloads.json` | Metadata for downloaded files. |
| `playlists/` | Saved playlists and favorites (`metadata.json` per folder, no audio). |
| `playlists-blackbox.json`, `queue-blackbox.json`, `runtime-audit.json` | Append-only audit logs. |
| `playlist-cache-policy.json`, `channel-volume-config.json`, `user-permissions.json` | Settings changed with admin commands. |
| `last_session_queue.tmp.json`, `queue_backup.json` | Auto-leave and `/reboot` queue recovery. |
| `quotes.txt`, `quote_guesser_data.json` | Quote backup and quote game scores. |
| `cloudflare_tunnel_url.json`, `bin/cloudflared` | Last quick-tunnel URL and the downloaded tunnel binary. |
| `discordmusic.pid` | PID of the running bot. On startup, a still-running process with that PID is stopped so only one copy runs. |
| `output.log` | Log file when started through `start.sh` or the systemd unit. |
