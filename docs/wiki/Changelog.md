# Changelog

The full changelog is kept in the repository as
[bugsplat-changelog.md](https://github.com/rofessori/discordmusic/blob/main/bugsplat-changelog.md).
`RECENT_UPDATES.md` holds a shorter user-facing summary, shown in Discord with
`/whatsnew`.

## Latest: 2026-12-17

**Security**

- The TV webhook no longer listens on all interfaces
  ([#36](https://github.com/rofessori/discordmusic/issues/36)). It binds to
  `127.0.0.1` by default; set `TV_WEBHOOK_BIND` to opt in to another address.
- The webhook secret is sent as `Authorization: Bearer <secret>` and compared in
  constant time. The JSON-body `secret` field still works but is deprecated.
- While bound to loopback, requests with a non-loopback `Host` header are
  rejected (DNS-rebinding protection). Bodies are capped at 8 KB. A busy port is
  logged instead of crashing startup.
- The persisted cloudflared tunnel URL is parsed and must be an `https`
  `*.trycloudflare.com` host.
- `update.py` and the web UI secret-key generation write `.env` with mode
  `0600`, like the setup wizard.
- `modules/update.py` is back in line with `update.py` (secret redaction and the
  refusal to write sensitive keys).
- `yt-dlp` 2026.12.12 and `yt-dlp-ejs` 0.9.0 for the 2026 yt-dlp advisories.

**Fixes**

- The web UI, cloudflared tunnel, session sweeper and TV webhook are started
  once per process instead of on every gateway reconnect. Background tasks are
  kept referenced.

**Cleanup and docs**

- Removed duplicated help helpers and unused imports (no behaviour change).
- New `docs/INSTALL.md`, `docs/CONFIGURATION.md`, `docs/SECURITY-HARDENING.md`
  and `docs/TROUBLESHOOTING.md`; rewritten `README.md`; updated
  `docs/COMMANDS.md` and `docs/FEATURES.md`.

**Action for operators:** if anything sends URLs to the TV webhook from another
machine, it will stop working after this update until you either tunnel to the
bot host or set `TV_WEBHOOK_BIND` (behind TLS or a firewall). Switch senders to
the `Authorization: Bearer` header. See [[Live TV and Streams]].

## Earlier highlights

- **2026-05:** web UI with automatic setup (secret key, packages, cloudflared
  quick tunnel, port handling), Spotify import without API keys, module move
  into `modules/`, quote guesser practice mode, saved playlists with soft delete
  and rescue, favorites, voice votes, restriction groups, security hardening of
  user-supplied URLs, and a fix for the Discord voice 4006 reconnect loop
  (`discord.py[voice]==2.7.1`, `davey`).
- **2025-08:** voice-client checks before playback; slash command error handler
  fixes.

Every entry is in `bugsplat-changelog.md`; the 2026-05 web UI, Spotify and module changes are summarised in `RECENT_UPDATES.md`.
