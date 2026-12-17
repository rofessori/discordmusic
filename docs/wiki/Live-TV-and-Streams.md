# Live TV and streams

The optional stream module lets admins play a live audio/video stream into a
voice channel, with automatic reconnects and an optional HTTP endpoint for
refreshing the stream URL.

## Enabling

```dotenv
TV_ENABLED=true
TV_STREAM_URL=https://example.com/live/stream.m3u8   # optional default
```

The `/tv` commands are only registered when the module is enabled and loaded.
All of them are admin only.

| Command | Purpose |
| --- | --- |
| `/tv start [url]` | Start a stream in your voice channel. Uses `TV_STREAM_URL` when no URL is given. Refuses while music is playing; use `/stop` first. |
| `/tv stop` | Stop the stream and disconnect. |
| `/tv update <url>` | Swap in a new URL. A live stream restarts with it immediately, without leaving voice; otherwise the URL is kept for the next `/tv start`. |

Music and the stream share the voice connection, so only one runs at a time.

## Supported stream types

The type is detected from the URL:

| Type | Detection | Handling |
| --- | --- | --- |
| YouTube live | `youtube.com`, `youtu.be`, `m.youtube.com`, `music.youtube.com` | Resolved with yt-dlp. The original URL is kept and re-resolved on every reconnect, because YouTube stream URLs expire. |
| RTMP | `rtmp://` | Passed to ffmpeg directly, without reconnect flags. |
| HLS | `.m3u8` | ffmpeg reconnect flags. |
| HTTP | any other `http(s)` audio/video stream | ffmpeg reconnect flags. |
| Provider preset | URL contains `tvkaista` | Adds the browser-style request headers that provider requires, plus reconnect flags. |

## Watchdog

If the stream drops, the bot reconnects automatically up to `TV_MAX_RESTARTS`
times (default 3) within `TV_RESTART_WINDOW_SECONDS` (default 60). After that it
posts `TV stream lost connection after N reconnect attempt(s).` and stops.
Usually the URL has expired; use `/tv update <url>` or `/tv start <url>`.

## URL-refresh webhook

Some stream URLs contain an access token that expires. Instead of running
`/tv update` by hand, a script or tool on the bot host can push the new URL over
HTTP.

The webhook starts only when `TV_ENABLED=true` **and** `TV_WEBHOOK_SECRET` is
set.

| Variable | Default | Meaning |
| --- | --- | --- |
| `TV_WEBHOOK_SECRET` | unset | Shared secret. Use a long random value. Without it no server is started. |
| `TV_WEBHOOK_PORT` | `8766` | Port, 1024 or higher. |
| `TV_WEBHOOK_BIND` | `127.0.0.1` | Listen address. Loopback values: `127.0.0.1`, `::1`, `localhost`. |

Generate a secret:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Routes

| Route | Purpose |
| --- | --- |
| `GET /tv/status` | Returns `tv-webhook ok`. No authentication. |
| `POST /tv/update` | Replaces the stream URL. A playing stream restarts with it and the channel gets a short notice. |

### Request

```bash
curl -sS -X POST http://127.0.0.1:8766/tv/update \
  -H "Authorization: Bearer $TV_WEBHOOK_SECRET" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com/live/stream.m3u8"}'
```

- Send the secret as `Authorization: Bearer <secret>`. It is compared in
  constant time. A `"secret"` field in the JSON body is still accepted when the
  header is missing, but it is **deprecated** and will be removed.
- `url` must start with `https://` or `rtmp://`.
- Bodies over 8 KB are rejected.
- While bound to loopback, requests whose `Host` header is not `127.0.0.1`,
  `::1` or `localhost` are rejected. This blocks web pages from reaching the
  endpoint through DNS rebinding.

| Response | Meaning |
| --- | --- |
| `200 ok` | URL accepted. |
| `400 bad json` / `400 url must be https or rtmp` | Malformed body or URL scheme. |
| `401 unauthorized` | Missing or wrong secret. |
| `403 forbidden host` | Non-loopback `Host` header while bound to loopback. |
| `413 body too large` | Body over 8 KB. |

If the port is busy, startup logs
`TV webhook server failed to start on <bind>:<port>: ...` and the bot keeps
running without the webhook.

### Bind address and remote access

Earlier versions listened on all interfaces (`0.0.0.0`); this was reported as
[issue #36](https://github.com/rofessori/discordmusic/issues/36) and fixed. The
webhook now binds to `127.0.0.1` unless `TV_WEBHOOK_BIND` says otherwise.

Keep the default. If the sender is on another machine, prefer an SSH tunnel:

```bash
ssh -L 8766:127.0.0.1:8766 user@bot-host
```

Only set `TV_WEBHOOK_BIND` to a non-loopback address if the endpoint sits behind
TLS (a reverse proxy) or a firewall that admits only the sender. The webhook
speaks plain HTTP, and the `Host` check is off when not bound to loopback. See
[Security Hardening: TV webhook](Security-Hardening#tv-webhook).

### Known limitations

- The web UI's port fallback can land on 8766 (see [[Web UI]]), which is also
  the webhook's default port. If both are enabled and port 8765 is taken, set
  `WEBUI_PORT` or `TV_WEBHOOK_PORT` explicitly so they cannot collide.
- Stream URLs may contain access tokens and appear in logs. Check logs before
  sharing them.
