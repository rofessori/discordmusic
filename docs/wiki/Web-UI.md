# Web UI

An optional browser interface for the queue, playlists and favorites, plus admin
pages. It is a FastAPI app served by uvicorn inside the bot process; there is no
separate service.

## Enabling

The web UI is **on by default** (`WEBUI_ENABLED=true`). On first start the bot:

1. installs missing `fastapi`/`uvicorn` packages with pip,
2. generates `WEBUI_SECRET_KEY` and writes it to `.env` (mode `0600`) if unset,
3. binds to `WEBUI_BIND_HOST:WEBUI_PORT` (default `127.0.0.1:8765`),
4. unless `WEBUI_CLOUDFLARED_AUTO=false`, starts a Cloudflare quick tunnel so
   `/webui` links work from anywhere.

Set `WEBUI_ENABLED=false` to turn it off completely.

## Getting in: `/webui`

Each user runs `/webui` in Discord and gets an ephemeral link (visible only to
them) containing a random session token.

- The link must be opened within **5 minutes**.
- The first request binds the session to that IP address; requests from another
  IP are rejected.
- Sessions expire after **2 minutes** without requests. An open tab polls every
  10 seconds, so it stays alive while open.
- Sessions live in memory and end when the bot restarts.
- Switching networks (Wi-Fi to mobile data) changes your IP and ends the
  session. Run `/webui` again.

### Permissions

A session can do what that Discord user can do: see their own playlists,
playlists they manage and public playlists, and edit only playlists they own or
manage (locked playlists: owner only). Admin status is taken when the link is
created; admin sessions can see and edit everything.

`WEBUI_SECRET_KEY` also works as a bearer token for full admin access without
Discord. Treat it as a master password; hand out `/webui` links instead.

## Features

- Now-playing bar with skip, pause/resume and ⭐ favorite.
- Live queue view; add a YouTube URL to the end of the queue.
- Playlists: browse, create, reorder tracks by dragging, remove tracks, add
  tracks by YouTube URL, manage managers (owners). Read-only view for playlists
  you can see but not edit.
- Favorites: list, remove, copy into a playlist.
- Spotify search: match a Spotify playlist and add results to a playlist (needs
  [[Spotify Import]]).
- Admin pages: status, recent logs, runtime config, audit log, users, all
  playlists, cache cleanup.
- The quote guesser game when enabled (see [[Quotes and Quote Guesser]]).

Not available in the web UI: deleting or renaming playlists, reordering the live
queue. Use the Discord commands.

## Networking

| Setup | Configuration |
| --- | --- |
| Quick tunnel (default) | `WEBUI_CLOUDFLARED_AUTO=true`. `cloudflared` is taken from `PATH`, then `bin/cloudflared`, otherwise downloaded from Cloudflare's GitHub releases into `bin/`. The URL is saved in `cloudflare_tunnel_url.json` so `/webui` works right after a restart while the new tunnel starts. |
| Your own domain | `WEBUI_CLOUDFLARED_AUTO=false`, `WEBUI_PUBLIC_URL=https://music.example.com`, and a reverse proxy or named tunnel pointing at `127.0.0.1:8765`. When a quick tunnel is running its URL takes priority over `WEBUI_PUBLIC_URL`. |
| Local only | `WEBUI_CLOUDFLARED_AUTO=false` and `WEBUI_PUBLIC_URL=http://127.0.0.1:8765`. |

The quick tunnel makes the login surface public on a random
`*.trycloudflare.com` hostname. Access still needs a valid session token or the
secret key. Read [Security Hardening: web UI](Security-Hardening#web-ui) before
deciding.

### Port handling

- If `WEBUI_PORT` is held by an older copy of this bot, that process is stopped
  and the port reclaimed.
- If it is held by something else, the next free port up to `+5` is used
  (8766–8770 for the default).
- If nothing is free, the server logs `Server could not bind to port …`.

## Known limitations

- **Player controls bypass voice rules.** Skip and pause in the web UI act
  immediately for any signed-in user. They do not go through voice votes, the
  same-voice-channel rule or restriction groups. Only hand out access where that
  is acceptable, or disable the web UI.
- **Forwarded headers are trusted from any source.** uvicorn runs with
  `proxy_headers=True` and `forwarded_allow_ips="*"` so IP binding works behind
  cloudflared or a proxy. If the server is bound directly to a LAN or public
  address, clients can send their own `X-Forwarded-For` and weaken the IP
  binding. Keep `WEBUI_BIND_HOST=127.0.0.1` behind a tunnel or a proxy that
  overwrites the header.
- **Port fallback can collide with the TV webhook.** The first fallback port is
  8766, which is also the default `TV_WEBHOOK_PORT`. If both are enabled, set one
  of the ports explicitly.

## Troubleshooting

| Message | Fix |
| --- | --- |
| `The web UI is warming up — the Cloudflare tunnel URL is not ready yet.` | Wait a few seconds and run `/webui` again. |
| `The web UI is running but no public URL is configured.` | Set `WEBUI_PUBLIC_URL`, or enable the quick tunnel. |
| `The web UI is not enabled.` | `WEBUI_ENABLED` is false or the module failed to load; check the log. |
| `[webui] cloudflared not available and auto-download failed.` | Install cloudflared from your package manager or set `WEBUI_PUBLIC_URL`. |

More in [[Troubleshooting]].
