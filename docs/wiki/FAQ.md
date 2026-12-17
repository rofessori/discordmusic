# FAQ

### Can one bot serve several Discord servers?

No. The bot is built for a single guild: slash commands are synced to `MY_GUILD`
only, and the queue and playback state are global. Run a separate copy (own
directory, own token) per server.

### Which sources can it play?

YouTube videos, YouTube playlists and YouTube search results. Other links are
rejected on purpose. Spotify playlists can be imported and are matched to
YouTube ([[Spotify Import]]). Admins can play live streams (HLS, RTMP, HTTP,
YouTube live) with the stream module ([[Live TV and Streams]]).

### Do I need Spotify API keys?

No. Public playlists are read from the Spotify web page. API credentials are an
optional fallback.

### Why does the bot need the Message Content intent?

The guided `/playlist new` flow reads your replies, and the quote backup reads
the quotes channel.

### Does it work on Windows?

Use WSL2 and follow the Linux instructions. The helper scripts assume bash and a
`venv/bin/` layout. Linux is the primary target; macOS works for direct runs and
`screen`.

### How much disk space does it use?

In download mode the cache is capped at 20 GB, played files are removed after
`DOWNLOAD_DELETE_DELAY_SECONDS`, and downloads stop below 512 MB free. Use
`/toggledownload` for stream-only mode, which uses no cache. See
[[Playback and Queue]].

### Why is the volume capped at 50 %?

Ear safety. Admins can go higher deliberately with `/volume_force`.

### Who counts as an admin?

The user in `ADMIN_USER_ID` and members with the role in `ADMIN_ROLE_ID`. Discord
server permissions do not make someone a bot admin. See [[Configuration]].

### Is the web UI exposed to the internet?

By default it listens on `127.0.0.1`, but the automatic Cloudflare quick tunnel
(`WEBUI_CLOUDFLARED_AUTO=true`) makes it reachable through a random public
hostname, protected by per-user session tokens. Turn the tunnel off if you do not
need it. See [[Web UI]] and [[Security Hardening]].

### How do I restart the bot from Discord?

`/reboot` (admin). It comes back only under a supervisor such as systemd with
`Restart=on-failure`; otherwise it just stops. See [[Running as a Service]].

### A song fails with "Sign in to confirm you're not a bot". What now?

Update yt-dlp, make sure Deno or Node is on the bot's `PATH`, and only then
consider a cookies file. See [[Troubleshooting]].

### Can I change the bot's language?

There is no translation system. Commands and most messages are in English; a
few Finnish aliases exist (`/nytsoi`, `jono`, `valmis`, `loppu`), and the quote
backup command is named `/backup_teekkari_quotes`.

### Where is my data stored?

All in the project directory: playlists in `playlists/`, audio in `cache/`,
settings and audit logs in JSON files. See
[Runtime files](Configuration#runtime-files).

### How do I report a security problem?

Privately, as described in the
[security policy](https://github.com/rofessori/discordmusic/blob/main/SECURITY.md).
Do not open a public issue with details.
