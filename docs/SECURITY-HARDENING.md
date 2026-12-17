# Security hardening guide

This is an operator guide for running the bot safely. To report a
vulnerability, see [SECURITY.md](../SECURITY.md) instead.

The short version:

1. Keep `.env` private (`chmod 600`) and never commit it.
2. Leave the web UI and the TV webhook bound to `127.0.0.1` (the defaults).
3. Decide deliberately whether you want the web UI on a public tunnel.
4. Give admin rights by user ID or role ID, not by role name.
5. Keep `yt-dlp` and the other dependencies up to date.

## Secrets and `.env`

Secrets the bot uses:

| Secret | Where | If it leaks |
| --- | --- | --- |
| `BOT_TOKEN` | `.env` | Full control of the bot account. Reset it in the Developer Portal immediately. |
| `WEBUI_SECRET_KEY` | `.env` (auto-generated) | Full admin access to the web UI API. Replace it and restart. |
| `TV_WEBHOOK_SECRET` | `.env` | Anyone who can reach the webhook can change the stream URL. Replace it and restart. |
| `SPOTIFY_CLIENT_SECRET` | `.env` (optional) | Rotate it in the Spotify developer dashboard. |
| YouTube cookies | file named by `YTDLP_COOKIEFILE` | Access to the YouTube/Google account the cookies came from. |

Recommendations:

- The setup wizard, `update.py` and the web UI's key auto-generation write
  `.env` with mode `0600`. If you create or copy it by hand, run
  `chmod 600 .env`.
- Run the bot as its own unprivileged user that owns the project directory.
- `.env`, `.env.backup` and `setup.tmp` are in `.gitignore`. `update.py` also
  writes `.env.bak.<timestamp>` backups, which contain the same secrets and are
  **not** ignored by git; delete old ones and never commit them.
- `setup.tmp` can hold the bot token while setup is unfinished. Finish or cancel
  setup rather than leaving it around.
- Do not paste logs into public issues without checking them. Logs contain
  Discord user IDs, server IDs and, for the TV module, stream URLs (which may
  contain access tokens).
- Do not use `.env.example` for real values; it is meant to be a template.
- If a token may have leaked, rotate it first and investigate afterwards.

## Network exposure

The bot itself only makes outbound connections (Discord, YouTube, Spotify,
Cloudflare). Two optional features open listening ports:

| Feature | Default address | Variable |
| --- | --- | --- |
| Web UI (FastAPI/uvicorn) | `127.0.0.1:8765` | `WEBUI_BIND_HOST`, `WEBUI_PORT` |
| TV webhook (aiohttp) | `127.0.0.1:8766` | `TV_WEBHOOK_BIND`, `TV_WEBHOOK_PORT` |

Neither needs to be reachable from the network for normal use. Keep both on
loopback and put a firewall in front of the host anyway.

### Web UI

How web UI access works:

- A user runs `/webui` in Discord and receives an ephemeral link with a random
  session token (144 bits). The link is valid for 5 minutes until first use.
- The first request binds the session to the client IP; requests from another
  IP are rejected. Sessions expire after 2 minutes without requests (an open tab
  keeps polling, so it stays alive).
- Each session is limited to what that Discord user may see and edit. Admin
  pages need a session created by an admin, or the `WEBUI_SECRET_KEY` used as a
  bearer token.

Things to be aware of:

- **The quick tunnel is public.** With `WEBUI_CLOUDFLARED_AUTO=true` (the
  default, and what the setup wizard writes) the web UI is reachable from the
  internet through a random `*.trycloudflare.com` hostname. Access still needs a
  valid session token or the secret key, but the login surface is public. If you
  do not need the web UI outside your own machine, set
  `WEBUI_CLOUDFLARED_AUTO=false`. If you do not need the web UI at all, set
  `WEBUI_ENABLED=false`.
- **Prefer a tunnel or reverse proxy over a direct bind.** uvicorn is started
  with proxy headers enabled and trusts `X-Forwarded-For` from any source, which
  is what makes the IP binding work behind cloudflared or a proxy. If you bind
  directly to a LAN or public address (`WEBUI_BIND_HOST=0.0.0.0`), clients can
  send their own `X-Forwarded-For` header, which weakens the IP binding. Keep
  `WEBUI_BIND_HOST=127.0.0.1` and put cloudflared, a named Cloudflare tunnel,
  Tailscale, or a reverse proxy (nginx, Caddy, Traefik) that overwrites
  `X-Forwarded-For` in front of it.
- **Use HTTPS** for anything that is not on loopback. Session tokens travel in
  the URL and in an `Authorization` header.
- The web UI player controls (skip, pause) act directly for any signed-in user;
  they do not go through Discord's voice votes or restriction groups. Only hand
  out access in servers where that is acceptable, or disable the web UI.
- The secret key is a master key. Do not share it; give people `/webui` links
  instead.

### TV webhook

The webhook lets an external tool (for example a browser extension or a script)
push a fresh stream URL to the bot. It only starts when `TV_ENABLED=true` **and**
`TV_WEBHOOK_SECRET` is set.

- It binds to `127.0.0.1` by default. Keep it there and run the sender on the
  same machine, or reach it through an SSH tunnel:
  `ssh -L 8766:127.0.0.1:8766 user@bot-host`.
- Send the secret as `Authorization: Bearer <secret>`. The old JSON-body
  `"secret"` field still works but is deprecated.
- While bound to loopback, requests with a non-loopback `Host` header are
  rejected. This stops web pages in your browser from reaching the webhook
  through DNS rebinding.
- Only change `TV_WEBHOOK_BIND` if the sender really is on another host, and
  then only behind TLS (a reverse proxy) or a firewall that allows just that
  sender. The webhook speaks plain HTTP, and the loopback `Host` check is off
  when it is not bound to loopback.
- Use a long random secret, for example `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`.

See [CONFIGURATION.md](CONFIGURATION.md#tv-webhook-request-format) for the
request format.

## Admin access

Admins can delete cache files, change runtime settings, view other users'
private favorites (after a confirmation), restart the bot, and use the TV
module. Choose them carefully.

- Use `ADMIN_USER_ID` for yourself and `ADMIN_ROLE_ID` for a group of admins.
  IDs cannot be changed by other server members.
- Keep `ALLOW_ADMIN_ROLE_NAME=false`. With it on, anyone who can create or
  rename a role called `ADMIN_ROLE_NAME` becomes a bot admin. The bot logs a
  warning while it is enabled.
- `ADMIN_USERNAME` is ignored for access control on purpose.
- If you use `ADMIN_ROLE_ID`, make sure only trusted people can assign that role
  (check who has Manage Roles and where the role sits in the role list).
- Use the runtime restriction groups (`/usergroup add <user> <group>`) to limit
  individual users, for example `nodownload` or `noskip`.

## YouTube cookies file

Only use `YTDLP_COOKIEFILE` if YouTube blocks your server's IP and nothing else
helps.

- Export cookies from a separate, throwaway Google account, not your personal
  one. The cookies are as good as a logged-in session.
- Store the file inside the project directory with mode `0600`, owned by the bot
  user, and keep it out of git (add it to `.gitignore` if you use a name other
  than the ones already ignored).
- Cookies expire. When they stop working, export new ones rather than reusing
  old copies.
- Remove the variable again once it is no longer needed.

## Input handling built into the bot

These protections are always on; they are listed so you know what not to turn
off or work around:

- Media URLs from users must be YouTube URLs. Other URLs, local addresses and
  private-network addresses are rejected before yt-dlp sees them. Plain search
  text is allowed.
- Downloaded files are named from a hash-like cache key, never from titles or
  user input, and every deletion checks that the path is a media file inside
  `cache/`.
- `YTDLP_NO_CHECK_CERTIFICATE` should stay `false`; turning it on disables TLS
  verification for yt-dlp.

## Keeping dependencies up to date

- Update regularly: `git pull` and `pip install --upgrade -r requirements.txt`
  (or `python3 update.py`).
- yt-dlp has had security advisories and breaks when YouTube changes. When the
  pinned version falls behind, `pip install --upgrade yt-dlp yt-dlp-ejs` is
  usually enough.
- The bot refuses to start with discord.py older than 2.6.0 or a yt-dlp older
  than its built-in minimum.
- The web UI and Spotify modules install missing packages with `pip` at
  startup. If you prefer to control every package that lands in the venv,
  install them yourself from `requirements.txt` before starting the bot, or turn
  those modules off.
- `bin/cloudflared` is downloaded from Cloudflare's GitHub releases when it is
  not on `PATH`. To control that binary yourself, install cloudflared from your
  package manager so it is found on `PATH` first.

## systemd sandboxing

`bot.service.example` already sets `NoNewPrivileges`, `PrivateTmp`,
`ProtectSystem=full`, `ProtectHome=true`, an empty `CapabilityBoundingSet`,
`LockPersonality` and `RestrictSUIDSGID`, with write access limited to the
project directory. Keep these settings when you adapt the unit, and run it as a
dedicated user rather than root.
