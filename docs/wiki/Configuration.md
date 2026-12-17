# Configuration

The bot is configured with environment variables. On startup `main.py` loads
`.env` from the project directory (the folder containing `main.py`). Variables
already set in the process environment (for example by systemd) are not
overwritten by `.env`.

The [[Setup Wizard]] writes the core values; everything can also be edited by
hand. Restart the bot after changing `.env`.

## Value rules

- **Booleans:** `1`, `true`, `yes`, `on` (any case) mean on. Anything else,
  including an empty value, means off. If the variable is not set at all, the
  default applies.
  - Exception: `WEBUI_CLOUDFLARED_AUTO` is on unless it is `0`, `false` or `no`.
- **Integers:** an empty value means "use the default". A non-number, or a value
  below the minimum, stops the bot at startup (for example
  `TV_WEBHOOK_PORT must be at least 1024.`).
- **Discord IDs** (`MY_GUILD`, `QUOTES_ID`, `ADMIN_USER_ID`, `ADMIN_ROLE_ID`)
  must be numeric, or the bot stops with
  `<NAME> must be a numeric Discord snowflake.`
- **Strings:** an empty value counts as not set.
- Some legacy lower-case names are accepted as aliases (listed below). Prefer
  the upper-case names.

## Core

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `BOT_TOKEN` (alias `bot_token`) | string | **required** | Discord bot token. The bot refuses to start without it and warns if the format looks unusual. |
| `MY_GUILD` (alias `my_guild`) | ID | **required** | The server the bot runs in. Slash commands are synced to this guild only. |
| `QUOTES_ID` (alias `quotes_id`) | ID | `0` | Quotes channel for `/backup_teekkari_quotes`. `0` disables it. |

## Admin access

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `ADMIN_USER_ID` (alias `admin_user_id`) | ID | unset | One user who always has bot admin rights. Recommended. |
| `ADMIN_ROLE_ID` (alias `admin_role_id`) | ID | unset | Members with this role are bot admins. |
| `ADMIN_ROLE_NAME` (alias `admin_role_name`) | string | `Bottiadmin` | Role *name* that grants admin, only when `ALLOW_ADMIN_ROLE_NAME=true`. |
| `ALLOW_ADMIN_ROLE_NAME` | boolean | `false` | Enables the role-name check. Anyone with Manage Roles can create or rename a role, so keep this off outside development; the bot logs a warning when it is on. |
| `ADMIN_USERNAME` (alias `admin_username`) | string | unset | **Ignored** for access control (usernames can change). The bot logs a warning if set. |

Set at least one of `ADMIN_USER_ID` or `ADMIN_ROLE_ID`. See
[Security Hardening: admin access](Security-Hardening#admin-access).

## Playback, downloads and cache

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `DOWNLOAD_DELETE_DELAY_SECONDS` (alias `download_delete_delay_seconds`) | integer 0–86400 | `600` | How long a played file is kept before cleanup. Changeable at runtime with `/setdeletetime`. |
| `YTDLP_COOKIEFILE` (alias `ytdlp_cookiefile`) | path | unset | Netscape-format cookies file for yt-dlp; relative paths are resolved against the project directory. Only when YouTube blocks the server. See [Security Hardening: YouTube cookies](Security-Hardening#youtube-cookies-file). |
| `YTDLP_NO_CHECK_CERTIFICATE` | boolean | `false` | Disables TLS verification in yt-dlp. Debug only. |
| `MAX_PLAYLIST_TRACKS` | integer ≥ 1 | `100` | Maximum tracks taken from one YouTube playlist link, and per guided `/playlist new` session. |
| `MAX_URLS_PER_MESSAGE` | integer ≥ 1 | `10` | Maximum links accepted from one message during guided `/playlist new`. |
| `PLAYLIST_PREDOWNLOAD_ENABLED` | boolean | `false` | Enables admin-only `/playlist predownload`. |

Fixed limits in `main.py` (not configurable via environment): starting volume
20 %, volume cap 50 %, hard cache cap 20 GB, bounded playlist cache 15 tracks /
3 GB, favorites cache cap 6 GiB, minimum free disk for downloads 512 MB,
non-admin queue limit 50.

## Web UI

See [[Web UI]].

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `WEBUI_ENABLED` | boolean | `true` | Starts the web UI and registers `/webui`. Missing packages are installed automatically. |
| `WEBUI_BIND_HOST` | string | `127.0.0.1` | Listen address. Keep loopback; see [Security Hardening: web UI](Security-Hardening#web-ui). |
| `WEBUI_PORT` | integer | `8765` | Preferred port. An older copy of this bot on the port is stopped; otherwise the next free port up to `+5` is used. |
| `WEBUI_SECRET_KEY` | string | auto-generated | Admin bearer token. Generated and written to `.env` (mode `0600`) on first start if unset. |
| `WEBUI_CLOUDFLARED_AUTO` | boolean (on unless `0`/`false`/`no`) | `true` | Starts a Cloudflare quick tunnel for public `/webui` links. URL saved in `cloudflare_tunnel_url.json`. |
| `WEBUI_PUBLIC_URL` | URL | unset | Base URL for `/webui` links when no quick-tunnel URL is known. A running quick tunnel takes priority. |

## Spotify import

See [[Spotify Import]].

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `SPOTIFY_ENABLED` | boolean | `true` | Registers `/spotify`. Missing packages are installed automatically. No API keys needed. |
| `SPOTIFY_CLIENT_ID` | string | unset | Optional; with the secret, enables the official API as a scraping fallback. |
| `SPOTIFY_CLIENT_SECRET` | string | unset | Optional secret for the fallback. |

## Quote guesser

See [[Quotes and Quote Guesser]].

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `QUOTE_GUESSER_ENABLED` | boolean | `false` | Daily game in the web UI. Needs `WEBUI_ENABLED=true` and attributed lines in `quotes.txt`. |

## Live TV / streams

See [[Live TV and Streams]].

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `TV_ENABLED` | boolean | `false` | Loads the stream module and registers admin-only `/tv`. |
| `TV_STREAM_URL` | URL | unset | Default stream for `/tv start`. |
| `TV_MAX_RESTARTS` | integer ≥ 1 | `3` | Automatic reconnects per restart window. |
| `TV_RESTART_WINDOW_SECONDS` | integer ≥ 10 | `60` | Length of the restart window. |
| `TV_WEBHOOK_SECRET` | string | unset | Enables the URL-refresh webhook. Without it no webhook server starts. |
| `TV_WEBHOOK_PORT` | integer ≥ 1024 | `8766` | Webhook port. |
| `TV_WEBHOOK_BIND` | string | `127.0.0.1` | Webhook listen address. Change only behind TLS or a firewall. |

## Setup wizard

| Variable | Default | Description |
| --- | --- | --- |
| `NO_COLOR` | unset | If set, `setup_assistant.py` prints without colours. |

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

Always `chmod 600 .env` if you create it by hand.

## Runtime files

The bot writes its state into the project directory. Most of these are
git-ignored; never commit their contents.

| Path | Contents |
| --- | --- |
| `.env`, `.env.backup` | Configuration and secrets. |
| `.env.bak.<timestamp>` | Backups from `update.py`. Contain secrets and are **not** git-ignored; delete old copies. |
| `setup.tmp` | Setup wizard progress; may hold the bot token until setup finishes. |
| `cache/`, `downloads.json` | Downloaded audio and its metadata. |
| `playlists/` | Playlists and favorites (metadata only). |
| `playlists-blackbox.json`, `queue-blackbox.json`, `runtime-audit.json` | Append-only audit logs. |
| `playlist-cache-policy.json`, `channel-volume-config.json`, `user-permissions.json` | Settings changed with admin commands. |
| `last_session_queue.tmp.json`, `queue_backup.json` | Auto-leave and `/reboot` recovery. |
| `quotes.txt`, `quote_guesser_data.json` | Quote backup and game scores. |
| `cloudflare_tunnel_url.json`, `bin/cloudflared` | Last quick-tunnel URL and the downloaded binary. |
| `discordmusic.pid` | PID of the running bot (used to stop older instances). |
| `output.log` | Log file under `start.sh` or systemd. |
