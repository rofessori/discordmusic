# Security hardening

An operator guide for running the bot safely. To **report** a vulnerability,
follow the [security policy](https://github.com/rofessori/discordmusic/blob/main/SECURITY.md)
instead.

The short version:

1. Keep `.env` private (`chmod 600`) and never commit it.
2. Leave the web UI and the TV webhook bound to `127.0.0.1` (the defaults).
3. Decide deliberately whether the web UI should be on a public tunnel.
4. Grant admin by user ID or role ID, not by role name.
5. Keep `yt-dlp` and the other dependencies up to date.

## Secrets

| Secret | Where | If it leaks |
| --- | --- | --- |
| `BOT_TOKEN` | `.env` | Full control of the bot account. Reset it in the Developer Portal immediately. |
| `WEBUI_SECRET_KEY` | `.env` (auto-generated) | Full admin access to the web UI API. Replace it and restart. |
| `TV_WEBHOOK_SECRET` | `.env` | Anyone who can reach the webhook can change the stream URL. Replace and restart. |
| `SPOTIFY_CLIENT_SECRET` | `.env` (optional) | Rotate it in the Spotify developer dashboard. |
| YouTube cookies | file in `YTDLP_COOKIEFILE` | Access to the Google account they came from. |

- The setup wizard, `update.py` and the web UI key generation write `.env` with
  mode `0600`. If you create or copy it by hand, run `chmod 600 .env`.
- Run the bot as its own unprivileged user that owns the project directory.
- `.env`, `.env.backup` and `setup.tmp` are git-ignored. `update.py` backups
  (`.env.bak.<timestamp>`) are **not**; delete old ones.
- `setup.tmp` can hold the bot token while setup is unfinished.
- Logs contain Discord user and server IDs and, for the stream module, stream
  URLs that may carry access tokens. Check before posting them anywhere.
- If a token may have leaked, rotate it first and investigate afterwards.

## Network exposure

The bot itself only makes outbound connections (Discord, YouTube, Spotify,
Cloudflare). Two optional features listen on ports:

| Feature | Default address | Variables |
| --- | --- | --- |
| Web UI (FastAPI/uvicorn) | `127.0.0.1:8765` | `WEBUI_BIND_HOST`, `WEBUI_PORT` |
| TV webhook (aiohttp) | `127.0.0.1:8766` | `TV_WEBHOOK_BIND`, `TV_WEBHOOK_PORT` |

Neither needs to be reachable from the network for normal use. Keep both on
loopback and run a host firewall anyway.

### Web UI

How access works: `/webui` gives a user an ephemeral link with a random
144-bit session token, valid 5 minutes until first use, then bound to the
client IP and expiring after 2 minutes of inactivity. Each session is limited
to that Discord user's rights. See [[Web UI]].

- **The quick tunnel is public.** With `WEBUI_CLOUDFLARED_AUTO=true` (the
  default, and what the setup wizard writes) the web UI is reachable on a random
  `*.trycloudflare.com` hostname. Access still requires a token, but the login
  surface is public. Set `WEBUI_CLOUDFLARED_AUTO=false` if you do not need
  remote access, or `WEBUI_ENABLED=false` if you do not need the web UI.
- **Prefer a tunnel or reverse proxy over a direct bind.** uvicorn trusts
  `X-Forwarded-For` from any source (`forwarded_allow_ips="*"`). Bound to
  `0.0.0.0`, clients can forge that header and weaken the IP binding. Keep
  `WEBUI_BIND_HOST=127.0.0.1` behind cloudflared, a named tunnel, Tailscale, or
  a reverse proxy (nginx, Caddy, Traefik) that overwrites the header.
- **Use HTTPS** for anything not on loopback; tokens travel in the URL and in an
  `Authorization` header.
- **Player controls bypass voice rules.** Web UI skip/pause act directly for any
  signed-in user, without votes, the same-channel rule or restriction groups.
- **The secret key is a master key.** Give people `/webui` links instead.

### TV webhook

Starts only when `TV_ENABLED=true` **and** `TV_WEBHOOK_SECRET` is set. See
[[Live TV and Streams]].

- Binds to `127.0.0.1` by default (since the fix for
  [issue #36](https://github.com/rofessori/discordmusic/issues/36); it used to
  listen on all interfaces). Keep it there and run the sender on the same host,
  or use an SSH tunnel: `ssh -L 8766:127.0.0.1:8766 user@bot-host`.
- Send the secret as `Authorization: Bearer <secret>`. The JSON-body `"secret"`
  field still works but is deprecated.
- While on loopback, requests with a non-loopback `Host` header are rejected,
  which blocks DNS-rebinding attacks from web pages in a local browser.
- Only change `TV_WEBHOOK_BIND` if the sender really is on another host, and
  then only behind TLS or a firewall that admits just that sender. The webhook
  speaks plain HTTP, and the `Host` check is off when not on loopback.
- Use a long random secret:
  `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`.

## Admin access

Admins can delete cache files, change runtime settings, view private favorites
(after confirmation), restart the bot and use the stream module.

- Use `ADMIN_USER_ID` for one person and `ADMIN_ROLE_ID` for a group. IDs cannot
  be changed by other members.
- Keep `ALLOW_ADMIN_ROLE_NAME=false`. With it on, anyone who can create or rename
  a role called `ADMIN_ROLE_NAME` becomes a bot admin.
- `ADMIN_USERNAME` is ignored for access control on purpose.
- With `ADMIN_ROLE_ID`, check who has Manage Roles and where the role sits in the
  role list.
- Limit individual users with restriction groups
  (`/usergroup add <user> <group>`), e.g. `nodownload` or `noskip`. See
  [Restriction groups](Playback-and-Queue#restriction-groups).

## YouTube cookies file

Only use `YTDLP_COOKIEFILE` if YouTube blocks the server's IP and nothing else
helps.

- Export cookies from a separate throwaway Google account; they are as good as a
  logged-in session.
- Keep the file inside the project directory, mode `0600`, owned by the bot
  user, and out of git.
- Replace expired cookies with fresh exports; remove the variable when no longer
  needed.

## Built-in input handling

Always on; listed so you know what not to work around:

- User-supplied media URLs must be YouTube URLs. Other sites, local and
  private-network addresses are rejected before yt-dlp sees them. Search text is
  allowed.
- Downloaded files are named from a cache key, never from titles or user input.
  Every deletion checks that the path is a media file inside `cache/`.
- Keep `YTDLP_NO_CHECK_CERTIFICATE=false`.

## Dependencies

- Update regularly: `git pull` and `pip install --upgrade -r requirements.txt`,
  or `python3 update.py`. See [[Updating]].
- The bot refuses to start with discord.py older than 2.6.0 or a yt-dlp older
  than its built-in minimum.
- The web UI and Spotify modules `pip install` missing packages at startup.
  Install from `requirements.txt` yourself if you want full control, or disable
  those modules.
- `bin/cloudflared` is downloaded from Cloudflare's GitHub releases when not on
  `PATH`. Install cloudflared from your package manager to control that binary.

## systemd sandboxing

`bot.service.example` sets `NoNewPrivileges`, `PrivateTmp`,
`ProtectSystem=full`, `ProtectHome=true`, an empty `CapabilityBoundingSet`,
`LockPersonality` and `RestrictSUIDSGID`, with write access limited to the
project directory. Keep these when adapting the unit, and run it as a dedicated
user rather than root. See [[Running as a Service]].
