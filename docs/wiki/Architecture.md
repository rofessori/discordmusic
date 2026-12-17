# Architecture

A developer's map of the code. The bot is a single Python process built on
discord.py; optional features are separate modules loaded at startup.

## Layout

```text
main.py               entry point: config, diagnostics, slash commands, playback,
                      queue, playlists, favorites, admin tools
quotes.py             quote storage helpers (quotes.txt)
modules/
  spotify_import.py   Spotify playlist reading and YouTube matching
  tv_stream.py        live-stream type detection, ffmpeg options, URL-refresh webhook
  quote_guesser.py    daily "who said it?" game logic and scores
  update.py           copy of the root update.py
webui/
  __init__.py         web UI bootstrap: dependency install, secret key, port
                      selection, uvicorn server, cloudflared quick tunnel, BotState
  server.py           FastAPI app and JSON API (/api/...)
  sessions.py         in-memory per-user session store (IP binding, TTLs)
  frontend/index.html single-page frontend served by the FastAPI app
setup_assistant.py    interactive setup wizard (stdlib only)
update.py             updater and health check (stdlib only)
spotify_import.py     older root copy, import fallback
tv_stream.py          older root copy, import fallback
quote_guesser.py      older root copy, import fallback
bot.service.example   systemd unit template
start.sh.example      background start script
stop.sh.example       stop script
RECENT_UPDATES.md     text shown by /whatsnew
bugsplat-changelog.md changelog
docs/                 reference documentation
```

## Startup sequence (`main.py`)

1. Load `.env` from the directory containing `main.py`. Configuration values
   are read at module level throughout `main.py` (`get_env_value`, `env_flag`,
   `env_int`); invalid values stop the process.
2. Single-instance check: stop an older instance recorded in
   `discordmusic.pid`, then write the current PID.
3. **Load optional modules** (see below) according to `WEBUI_ENABLED`,
   `SPOTIFY_ENABLED`, `TV_ENABLED` and `QUOTE_GUESSER_ENABLED`.
4. Create the discord.py `Client` with the `message_content` and `voice_states`
   intents.
5. Run startup diagnostics (dependency versions, voice stack, ffmpeg, JavaScript
   runtime, write access, disk space, quotes file). Blockers raise
   `SystemExit("Startup aborted due to blocking configuration errors.")`.
6. `setup_hook` copies commands to `MY_GUILD` and syncs them.
7. `on_ready` syncs again, then starts the web UI (server, tunnel, session
   sweeper) and the TV webhook. `on_ready` fires after every gateway reconnect,
   so both are guarded to start **once per process**. Long-running background
   tasks are kept referenced so they are not garbage-collected.

## Module loading and fallback copies

Each optional module is imported from the `modules/` package first. For
backwards compatibility during the move into `modules/`, `main.py` falls back to
the older copies in the project root if the package import fails:

| Feature | Primary import | Fallback |
| --- | --- | --- |
| Spotify import | `modules.spotify_import` | `spotify_import` (root) |
| Live streams | `modules.tv_stream` | `tv_stream` (root) |
| Quote guesser | `modules.quote_guesser` | `quote_guesser` (root) |
| Web UI | `webui` package | none |

Modules expose `check_dependencies()`. For Spotify and the web UI, missing
packages are installed with `pip` into the running interpreter; if they are
still missing, the module is disabled with a log line. The stream module only
reports missing packages.

When changing module code, edit the `modules/` version. The root copies are
legacy and may lag behind.

> **Known limitation:** the quote guesser loading block appears twice in
> `main.py`. The second block imports the **root** `quote_guesser` directly and
> replaces the instance created from `modules.quote_guesser`, so with
> `QUOTE_GUESSER_ENABLED=true` the root copy is the one in use. Keep both copies
> in sync until this is cleaned up.

`modules/update.py` is not imported by the bot; it mirrors the root `update.py`
and should be kept identical to it.

## Web UI

- `webui.start()` runs inside the bot's asyncio loop: installs missing packages,
  ensures `WEBUI_SECRET_KEY`, picks a port (`_assimilate_or_find_port`: reclaim
  from an older bot instance, else try `+1`…`+5`), configures the FastAPI app
  and starts an embedded uvicorn server (signal handlers disabled), then
  optionally launches `cloudflared tunnel --url http://127.0.0.1:<port>` and
  captures the `*.trycloudflare.com` URL from its output.
- `BotState` gives the API access to the live `client` and `queue` objects.
- `webui/sessions.py` stores sessions in memory: tokens from
  `secrets.token_urlsafe`, `CREATION_TTL` 300 s before first use,
  `INACTIVITY_TTL` 120 s after, IP bound on first request. A sweeper task in
  `main.py` removes expired sessions every 30 s.
- `webui/server.py` authenticates every API call with a Bearer token (session
  token or `WEBUI_SECRET_KEY`), scopes playlists by owner/manager/visibility and
  gates `/api/admin/*` on admin status. It also keeps an in-memory log buffer for
  the admin logs page. A catch-all route serves the frontend.

## Live-stream module

`modules/tv_stream.py` contains `detect_stream_type()` (YouTube, RTMP, HLS,
HTTP, provider preset), URL resolution through yt-dlp for YouTube live, the
ffmpeg input options per type, and `start_webhook_server()` (aiohttp, Bearer
auth with `hmac.compare_digest`, loopback `Host` guard, 8 KB body cap). The
watchdog and `/tv` commands live in `main.py`.

## Data files

All state is in the project directory as JSON or text; there is no database.

| Data | Location | Notes |
| --- | --- | --- |
| Playlists | `playlists/<safe-name>-<id>/metadata.json` | 8-character URL-safe id, owner, managers, visibility, lock, cache mode, ordered tracks. |
| Favorites | `playlists/favorites-<user-id>/metadata.json` | Same track shape as playlists. |
| Audio cache | `cache/<cache-key>.<ext>`, `cache/plst-<cache-key>.<ext>` | Cache key = URL-safe base64 of the canonical watch URL. |
| Download metadata | `downloads.json` | |
| Runtime settings | `playlist-cache-policy.json`, `channel-volume-config.json`, `user-permissions.json` | Changed by admin commands. |
| Audit logs | `playlists-blackbox.json`, `queue-blackbox.json`, `runtime-audit.json` | Append-only. |
| Recovery | `last_session_queue.tmp.json`, `queue_backup.json` | Auto-leave and `/reboot`. |
| Quotes | `quotes.txt`, `quote_guesser_data.json` | `quotes.txt` is relative to the working directory. |

The full list is in [Runtime files](Configuration#runtime-files).

## Helper scripts

- `setup_assistant.py` and `update.py` use only the standard library so they run
  before the venv exists. Both write `.env` with mode `0600`.
  `setup_assistant.py --self-test` runs its internal checks.
- See [[Setup Wizard]] and [[Updating]].
