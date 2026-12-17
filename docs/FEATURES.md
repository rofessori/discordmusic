# features

## name

discord music bot - youtube-backed voice playback and quote utilities for one discord guild.

## synopsis

the bot joins a discord voice channel, resolves youtube urls, youtube playlist urls, favorites, or search text with `yt-dlp`, and plays audio through `ffmpeg`. it keeps an in-memory song queue, tracks the current session history, can cache downloaded audio for playback, supports local saved playlists and per-user favorites, and includes quote backup/random quote commands for a configured quotes channel.

## playback technology

- `discord.py[voice]` provides slash commands, guild command sync, voice connection handling, and reaction events.
- `yt-dlp` resolves youtube urls, youtube playlist urls, or search terms, extracts metadata, checks duration/filesize, and downloads audio when download mode is enabled. raw non-youtube urls are rejected before extraction.
- `ffmpeg` feeds the selected audio source into discord voice playback.
- `yt-dlp-ejs` plus `deno` or `node` supports current youtube javascript challenge handling.
- `.env` values configure the bot token, guild id, quotes channel id, and optional admin identity.

## download-and-play mode

download mode is enabled by default. in this mode the bot downloads audio before playback, stores media files under `cache/`, and stores metadata in `downloads.json`.

download mode exists to make playback more stable after extraction succeeds: once the file is local, discord playback reads from disk instead of relying on a live youtube stream for the whole song. the bot also:

- reuses cached files when the same youtube video is requested again.
- prefers playlist long-term cache files named `cache/plst-<cache-key>.<ext>` before normal cache files named `cache/<cache-key>.<ext>`.
- adopts exact legacy cache filenames such as `cache/<youtube-id>.<ext>` and `cache/plst-<youtube-id>.<ext>` into the canonical cache-key filename when that video is requested.
- removes cached files older than one hour on startup.
- schedules played files for deletion after playback. the default delay is 600 seconds and can be changed with `DOWNLOAD_DELETE_DELAY_SECONDS` or at runtime by admins with `/setdeletetime <seconds>`.
- enforces duration and cache-size limits, with stricter behavior for non-admin users.
- asks admins to confirm unusually large downloads instead of downloading silently.
- refuses downloads when free disk space is below the configured safety floor.
- deletes only validated media files from `cache/`.

cache keys are url-safe base64 of the canonical youtube watch URL. raw youtube titles and user-provided text are not used in downloaded filenames. the hard cache cap is 20 GB; when the cap is reached, new downloads are skipped and playback falls back to streaming.

users in the runtime `nodownload` group always stream. their requests skip normal cache lookup/download and their favorites are not eligible for favorites autocache.

`/purgecache` logs and reports the important purge counts: files scanned, removed, bytes freed, current file kept, unsafe or non-media entries skipped, failed deletions, and stale metadata removed.

admins can use `/cachequeue` to immediately walk the current song plus upcoming queue and cache eligible tracks into root `cache/`. the pass reuses existing safe cache files, skips tracks requested by users in `nodownload`, respects the hard cache cap, and writes start/finish entries to `queue-blackbox.json`.

## stream-only mode

admins can use `/toggledownload` to switch between download-and-play and stream-only mode. stream-only mode skips the local file cache and asks `yt-dlp` for a direct stream url. this uses less disk space, but playback depends more directly on the remote stream staying healthy.

admins can use `/togglelog download` to keep normal INFO logging while enabling editable `/play` download log messages in Discord. `/togglelog debug` enables both DEBUG logging and the download log, while `/togglelog admin` and `/togglelog all` enable the larger user-space operation trail. `/play show_download_log:true` shows the same sanitized progress log for one request without changing the global toggle. the message is posted before voice connection work, then edited through voice join, metadata extraction, cache lookup, download progress, and ffmpeg startup. when yt-dlp reports byte totals it includes an ASCII progress bar, downloaded amount, speed, cache state, format id, and final ffmpeg playback path without exposing local absolute file paths. reacting with the cleanup emoji collapses the log back to a normal summary.

## queue and playback flow

the queue is an in-memory list of upcoming track dictionaries. `/play` starts playback immediately when nothing is playing, or queues the track when something is already playing. single-track `/play` requests can include the `repeat` option or a trailing `-repeat <count>`; counts through 20 queue explicit repeat plays, while larger values become repeat-one loop until repeat is turned off. allowed users can also set single-track speed with the `speed` option or trailing `--speed:<number>` from 0.1x to 2x. youtube playlist links are expanded into a single playlist block: pure playlist links start at the first extracted item, while watch links containing both `v=` and `list=` start from the selected video when possible and queue the remaining extracted items after it. `/enqueue` and `/q` add to the end of the queue. `/playtop` inserts a new track or youtube playlist block at the front so it plays next. `/queuefirst` and `/qfirst` move an existing queued item, saved playlist, or youtube playlist link to the front. `/queue links:true` can show youtube urls with queued songs unless an admin has disabled queue links.

when a track ends or is skipped, the bot pops the next queued track and starts it. session history is also kept so `/getqueue` can show whether requested songs are playing, queued, played, or removed. non-admin queueing is capped to limit public-server abuse. youtube playlist URL extraction is capped by `MAX_PLAYLIST_TRACKS`, and queued playlist entries are resolved through the normal safe track-fetch path when they reach playback.

`/skip`, `/stop`, `/volume`, previous-track, and guarded repeat-off are vote-based for non-admins in the bot's voice channel. quorum is 50% of the current human members in that voice channel, rounded up, and bots are excluded. admins always bypass votes. admins can disable voice votes from `/config show`; when disabled, same-channel non-admins act directly too, while restriction groups still block restricted actions. the `🔂` now-playing reaction toggles repeat-one for the current track; repeat-off is instant for ordinary use, but after two other recent repeat-off toggles for the same song it uses the same voice quorum unless the user is an admin or voice votes are disabled. `/nowplaying` reposts the current controls without the YouTube URL and uses an admin-configurable per-channel cooldown for non-admins. the bot starts at 20% volume. normal volume paths are capped at 50% for ear safety, including `/volume`, `/volume_session`, and `/volume_default`; admins can use `/volume_force` when intentionally going louder, and can optionally save that forced level as a channel default in `channel-volume-config.json`.

admins can enable `/autoleave` so that if the bot is alone in voice for the configured delay, it saves the current song plus upcoming queue to `last_session_queue.tmp.json`, disconnects, and reports that the session can be started again with `/play:last`. the saved session is restored by running `/play` with `last`, `play:last`, or `/play:last` as the value. restore files must be recent, marked as auto-leave recovery, and contain playable tracks; stale or legacy files are rejected and logged to `queue-blackbox.json` so an accidental restart does not revive unrelated old audio.

admins also have a hidden voice-placement utility that is intentionally not listed in normal help: it can connect or move the bot to a voice channel by exact or unique partial channel name, or to the voice channel where a selected user currently is. moving an already connected bot preserves playback and applies that channel's configured volume default.

admins can use `/config show` as a debug panel for runtime settings. the panel lists each toggle with a reaction emoji and edits itself after an admin changes download mode, Discord download logs, Python DEBUG logging, admin operation trail, queue-link display, auto-leave, favorites autocache, force-global playlist cache, playlist cache default mode, playspeed allow-all, `/nowplaying` cooldown, public access to `/status play`, or voice votes. `/userstats <user>` shows one user's groups, favorites, playspeed access, voice vote mode, playlists, queued/session requests, and retained recent command/music request memory.

`/whatsnew` displays the user-facing recent update summary from root `RECENT_UPDATES.md`. keep that file concise enough for a Discord message when recent feature work should be visible in-server.

## playlists

playlists are stored locally under `playlists/<safe-name>-<playlistid>/metadata.json`. each playlist has an 8-character url-safe id, name, generated timestamp, lock state, visibility, owner discord id/name, manager user ids, cache mode, and ordered track entries. playlist folders are metadata-only; downloaded audio files never live under `playlists/`.

track entries include the youtube id, canonical youtube URL, cache key, cache mode, optional `cache_path`, media extension, and added-by metadata. if `cache_path` is missing or unsafe, playback ignores it and streams or downloads through the normal safe path.

users can create private or public playlists with `/playlist new`. without arguments it starts a guided flow: the bot asks for a playlist name, accepts one or more youtube video or playlist urls, supports `done`/`finish`/`valmis`/`loppu`/`stop`, and saves only when the user finishes. users can also import the upcoming queue directly with `/playlist new <name> current`; `currentqueue` and `jono` are aliases for that import mode. queue import creates the playlist immediately, then keeps a short add-more flow open for extra youtube urls.

users can browse playlists with `/playlist list`, inspect with `/playlist show`, inspect/edit with `/playlist edit`, play directly with `/playlist play`, add the current song, a queued song, a youtube video url, or a youtube playlist url with `/playlist add`, and bulk-fill a playlist from queued songs with `/playlist fill current <name>`. fill skips songs already in that playlist. owners can allow another user to manage the playlist with `/playlist addmod`. owners and admins can rename playlists with `/playlist rename` and lock playlists so managers cannot edit them.

playlist removal is soft by default. `/playlist remove <name>` asks for confirmation, marks the playlist deleted, and keeps it rescueable for 600 seconds. `/playlist rescue` lists deleted playlists that still exist on disk, and `/playlist rescue <name>` restores one for the owner or an admin. admins may remove immediately with `-now`; `-now -force` also skips the confirmation prompt. admins editing another user's playlist through edit/remove/move are reminded and asked to confirm unless they pass `-force`.

`playlists-blackbox.json` is an append-only audit record in the repository root. it stores playlist create/remove/rescue events with playlist name/id, owner, managers, and the playlist's youtube link list.

playlist references accept both `playlist:name` and exact playlist names. `/playlist play <name>` and `/play playlist:name` start or queue a playlist. `/enqueue playlist:name` and `/q playlist:name` queue it. `/queuefirst playlist:name` and `/qfirst playlist:name` move an existing playlist block to the front, or queue that playlist to play next.

while a playlist is actively playing, normal song requests are placed after the active playlist block. the `👍`/`👎` prompt to move a song next is only shown for non-admins when voice votes are enabled and at least three human users are in voice. admins move next directly, disabled voice votes move next directly, and small voice sessions keep the song after the playlist without prompting.

playlist cache behavior is admin-controlled. the persistent global default is bounded caching, where playlist playback queues or starts immediately and then warms cache in the background for up to the first 15 tracks or 3 GB. the rest streams when needed. admins can use `/playlist cacheglobal` to change the global default, `/playlist cachemode` to override a playlist, `/cachestatus` to inspect cache use, and `/purgecache` to delete validated cache files. per-playlist modes are `follow_global`, `streaming`, `bounded`, and `keep_cached`.

the admin-only `/playlist predownload` command is disabled by default. enabling `PLAYLIST_PREDOWNLOAD_ENABLED=true` lets admins permanently download playlist audio into `cache/` with `plst-<cache-key>.<ext>` names without exposing that capability to normal users.

## favorites

favorites are special per-user playlists stored as metadata under `playlists/favorites-<user-id>/metadata.json`. they use the same track metadata shape as normal playlists, but they are managed through `/favorites` and the now-playing `⭐` reaction instead of the generic `/playlist` edit commands.

reacting `⭐` on the current now-playing message toggles that song in the reacting user's favorites, deduped by youtube id or URL. pressing it once saves the song and pressing it again removes that saved entry. the bot edits the now-playing message with a short notice such as `⭐ user added this to their favorites.` or `⭐ user removed this from their favorites.` and resets that notice when the next now-playing song is published. add/remove events are logged.

favorites are private by default. `/favorites privacy public` lets other users play or list them with `/favorites play user`, `/favorites list user`, or `/play -favorites username`. private favorites are denied to normal users. admins can play private favorites only after accepting a `👍`/`👎` warning prompt.

favorites privacy is not strong secrecy. it is a social bot visibility setting: admins can override it through the bot with confirmation, and anyone with filesystem access can read the metadata files.

favorites autocache is off by default and controlled by admins through `/favorites cacheglobal` and `/favorites cacheuser`. cached favorite media lives in root `cache/` as `plst-<cache-key>.<ext>` files, never in playlist folders. global favorites cache is capped at 6 GiB. the cache pass is balanced round-robin across eligible users so one user's favorites cannot consume the whole cap before other users are considered. by default it considers 30 tracks per user; the system supports up to 100 stored favorites per user.

`/favorites status` shows the caller's visibility, favorite count, cache eligibility, global favorites cache policy, and assigned restriction groups.

## now-playing controls

the now-playing message is the control surface for playback. it shows:

- a note emoji.
- a bold song title.
- an italic youtube url.
- reaction controls for favorite, previous, pause/resume, next, repeat-one, and queue display.

the bot tries to edit the latest now-playing message when no one has posted after it in the same channel. if another message exists after it, the bot sends a new now-playing message and removes playback-control reactions from the old one.

the `📜` reaction toggles the current queue above the now-playing block. the queue section uses bold numbered titles, optional italic urls, a divider, and then the current song. admins can use `/disablelinks` to hide urls from queue-style displays for the current bot session. users must be in the same voice channel as the bot to use playback-affecting commands or now-playing reactions, unless they are admins.

## runtime user restriction groups

admins can assign runtime restriction groups with `/usergroup add`, `/usergroup remove`, and `/usergroup list`. users can see their own status with `/permissions`; users without groups see `normal user`. group state is stored in `user-permissions.json`, which is runtime configuration and should not be committed.

the supported groups are:

- `nodownload`: user requests always stream and do not create normal downloads or favorite cache entries for that user.
- `novolumechange`: blocks `/volume`.
- `noplaylistcreate`: blocks guided playlist creation and queue-import playlist creation.
- `noqueueskip`: blocks `/playtop` while playback is active plus `/queuefirst` and `/qfirst`.
- `noskip`: blocks `/skip`, skip reactions, and skip vote participation.
- `norepeat`: blocks repeat reaction use and `/play repeat`.
- `playspeed`: grants `/playspeed` and `/play speed` when admins have not enabled playspeed for everyone.

playlist list/edit views use `◀️` and `▶️` reactions for pages. only the newest playlist view remains interactive. `/help` is compact by default and expands in place when users react with `📖`; expanded help is split into pages controlled by `◀️` and `▶️` so each edit stays below Discord's message-size limit. every root slash command has a manpage-style page through `/help command:<command>`, for example `/help command:nytsoi`. playlist help is available with `/help topic:playlists`, `/help command:playlist new`, and `/help topic:playlist command:new` style selectors.

## security hardening

- media input is youtube-only for URLs; plain search text is still supported.
- local, private-network, and non-youtube URLs are rejected before `yt-dlp` runs.
- admin privileges come from numeric `ADMIN_USER_ID` or `ADMIN_ROLE_ID`. the role-name check (`ADMIN_ROLE_NAME`) only applies when `ALLOW_ADMIN_ROLE_NAME=true` and logs a startup warning; username-based admin overrides are ignored.
- the optional web ui and tv webhook listen on `127.0.0.1` by default. see [SECURITY-HARDENING.md](SECURITY-HARDENING.md) for the operator guide.
- `/purgequeue` and `/purgecache` are admin-only and all downloaded-file deletion goes through path validation.
- dependency minimums include `aiohttp>=3.13.4,<4.0` for 2026 DoS fixes and `python-dotenv>=1.2.2,<2.0` for the `.env` symlink rewrite fix. `yt-dlp` is pinned to a release that includes the 2026 security fixes.
- files that hold secrets (`.env`, `.env.backup`, `setup.tmp`) are written with mode `0600`.

## status and session audit

the bot keeps a session-only audit of music suggestions and recent slash commands. suggestion logs include the user, command, raw requested value or queue position, and resolved track metadata when available. `/status` shows the latest suggestion by default, `/status view:session` shows the music suggestion history, and `/status view:commands` shows the last five slash commands. `/status view:play` shows detailed current playback diagnostics, including any known codec, bitrate, BPM, duration, position estimate, cache file, playback speed, repeat state, queue length, and voice state. admins can make only the playback view public through `/config show`; all other status views remain admin-only. this audit lives in memory and resets when the bot restarts.

impactful runtime actions also append sanitized JSON entries to `runtime-audit.json`. this local file records config toggles, cache purge/cachequeue, queue clears that delete files, delayed cleanup, cache hits/downloads, stream fallbacks, active playlist placement decisions, and `/play last` recovery decisions. it is operational state, not a committed fixture.

when YouTube search selects an unavailable first result, the bot tries a bounded set of fallback search results before failing. if YouTube still reports an unavailable/private/deleted video, users see a specific availability message instead of a generic queue failure. admins get an extra hint when the host has no `deno` or `node` JavaScript runtime for yt-dlp.

## restorequeue purpose

`/restorequeue` is a recovery command for admins. it exists for two cases:

- after `/clear_queue`, the bot keeps a short in-memory backup so an accidental clear can be reversed.
- before `/reboot`, the bot writes the current queue and current track to `queue_backup.json`, allowing the queue to be restored after the bot comes back.

restores are time-limited to avoid bringing back stale queues long after the listening session has moved on.

## spotify import

enabled by default (`SPOTIFY_ENABLED=true`). no spotify developer account is needed: the bot reads public playlists from the `open.spotify.com` page. the python packages it uses (`ytmusicapi`, `rapidfuzz`, and `spotipy` for the optional api fallback) are listed in `requirements.txt` and are installed automatically at startup if missing. if `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET` are set, the official spotify web api is used as a fallback when page scraping fails. users in `noplaylistcreate` cannot use import commands.

`/spotify import <url>` takes a spotify playlist url, uri (`spotify:playlist:...`), or bare id. it reads the playlist, then searches youtube music for each track (up to 5 candidates). each candidate gets a confidence score from four components: title similarity (40%), artist similarity (30%), duration match (20%), and youtube result type — official audio, music video, or user upload (10%). scores are computed with fuzzy string matching after normalizing text to remove accents, featured-artist annotations, official/lyrics suffixes, and extra whitespace.

candidates below 0.30 are discarded. a track whose best candidate scores 0.82 or more is accepted automatically. anything between 0.30 and 0.82 goes to manual review, marked 🟡 from 0.50 and 🔴 below that. tracks with no usable candidate are reported as unmatched. if `auto:true` is passed, only auto-accepted tracks are imported and no review message is posted.

after processing, the bot posts a summary message showing how many tracks auto-accepted, how many need review, and how many were dropped. reactions on that message drive the import:

- `✅` — accept all auto-accepted tracks and save the playlist immediately, skipping uncertain ones.
- `🚫` — accept auto-accepted tracks and discard the uncertain ones.
- `🔍` — step through each uncertain track one by one.

during per-track review:

- `👍` — accept this match.
- `👎` — skip this track.
- `🔄` — try the next youtube result for this track.
- `⏭️` — skip all remaining uncertain tracks and finish.

only the user who ran `/spotify import` can interact with the review. the session expires after 10 minutes. the resulting playlist is saved like any other bot playlist and can be edited with `/playlist edit`. `/spotify status` shows the progress of your current import.

the web ui has a spotify search panel that runs the same matching and lets you add results to a playlist.

## web ui

enabled by default (`WEBUI_ENABLED=true`). the server is a fastapi app run by uvicorn inside the bot's asyncio event loop — no separate process. setup is automatic on first start:

- missing `fastapi`/`uvicorn` packages are installed with pip.
- `WEBUI_SECRET_KEY` is generated and written to `.env` (mode `0600`) if it is not set.
- the server binds to `WEBUI_BIND_HOST:WEBUI_PORT` (default `127.0.0.1:8765`). if the port is held by an older copy of this bot, that process is stopped; if it is held by something else, the next free port (up to +5) is used.
- unless `WEBUI_CLOUDFLARED_AUTO=false`, a cloudflare quick tunnel is started so links work from anywhere. `cloudflared` comes from `PATH`, then `bin/cloudflared`, otherwise it is downloaded into `bin/`. the tunnel url is saved to `cloudflare_tunnel_url.json` so `/webui` has a url right after a restart while the new tunnel starts.

**per-user sessions:** each user runs `/webui` in Discord and receives an ephemeral link (visible only to them) containing a random session token. the link must be opened within 5 minutes. the first HTTP request binds the session to that IP address; requests from a different IP are rejected. sessions expire after 2 minutes of inactivity — the open tab polls now-playing every 10 seconds, which keeps the session alive. when a session expires or the IP does not match, the page says so and asks for a new `/webui` link. sessions live in memory and end when the bot restarts.

**permission scoping:** each session is limited to what that Discord user can access. a user sees their own playlists, playlists where they are a manager, and public playlists, and can edit only playlists they own or manage (locked playlists: owner only). admin status is taken from the bot's normal admin check when the link is created. admin sessions see and can edit everything.

**`WEBUI_SECRET_KEY` admin bypass:** the secret key also works directly as a bearer token for admin access without going through Discord. keep it private.

**what it does:**

- now-playing bar with skip, pause/resume and favorite (⭐) buttons.
- live queue view, and adding a youtube video url to the end of the queue.
- browse playlists you can access; create new playlists; open a playlist to reorder tracks by dragging, remove tracks, add tracks by youtube url, and manage managers (owners).
- read-only view for playlists you can see but not edit.
- favorites: list, remove, and copy favorites into a playlist.
- spotify search: match a spotify playlist to youtube and add the results to a playlist (needs the spotify module).
- admin pages: bot status, recent logs, runtime config, audit log, users, all playlists, and a cache cleanup button.
- quote guesser game when `QUOTE_GUESSER_ENABLED=true` (see [quotes](#quotes)).

**what it does not do:** delete or rename playlists, or reorder the live queue. use the discord commands for those.

note: web ui skip and pause act immediately for any signed-in user. they do not go through voice votes, the same-voice-channel rule, or restriction groups.

**networking:**

- default: `127.0.0.1:8765`, reachable through the quick tunnel.
- your own domain: set `WEBUI_CLOUDFLARED_AUTO=false` and `WEBUI_PUBLIC_URL=https://your.domain`, and point a reverse proxy or named tunnel at `127.0.0.1:8765`. when a quick tunnel is running its url takes priority over `WEBUI_PUBLIC_URL`.
- the server trusts `X-Forwarded-For` (uvicorn proxy headers) so ip binding works behind a proxy. for that reason keep it on loopback behind a proxy rather than binding it to a public address. see [SECURITY-HARDENING.md](SECURITY-HARDENING.md#web-ui).

## live tv / stream

activate by setting `TV_ENABLED=true` in `.env`. admin-only commands: `/tv start`, `/tv stop`, `/tv update`.

streams live audio into a discord voice channel. the stream type is detected from the url:

- **YouTube livestreams** (`youtube.com`, `youtu.be`, `m.youtube.com`, `music.youtube.com`) — the bot resolves the real stream url via yt-dlp before playback. the original YouTube url is kept so it can be re-resolved on reconnect (YouTube stream urls expire).
- **RTMP** (`rtmp://` url) — handed directly to FFmpeg. no reconnect flags (not valid for RTMP).
- **generic HLS** (`.m3u8` url) — FFmpeg reconnect flags, no custom headers.
- **generic HTTP** audio/video streams — FFmpeg reconnect flags, no custom headers.
- **tvkaista.org HLS** (`tvkaista` in the url) — a built-in preset that adds the browser-style request headers that provider requires, plus reconnect flags.

music and the tv stream share the voice connection: `/tv start` refuses while music is playing.

**url refresh:** some stream urls contain an access token that expires. use `/tv update <url>` to swap in a fresh url; if the stream is live it restarts immediately with the new url, without leaving voice. for YouTube livestreams the bot re-extracts on each reconnect automatically.

**watchdog:** if the stream drops, the bot reconnects automatically up to `TV_MAX_RESTARTS` times within `TV_RESTART_WINDOW_SECONDS` seconds, then posts a message and stops. configure both in `.env`.

**optional url-refresh webhook:** set `TV_WEBHOOK_SECRET` in `.env` to start a small HTTP server (port `TV_WEBHOOK_PORT`, default 8766). a browser extension or script on the same machine can POST fresh stream urls to it, so nobody has to run `/tv update` by hand. the server listens on `127.0.0.1` only by default; override with `TV_WEBHOOK_BIND` only if you need remote access and have put it behind tls or a firewall. clients POST `{"url": "..."}` to `http://127.0.0.1:8766/tv/update` with an `Authorization: Bearer <TV_WEBHOOK_SECRET>` header; the old `"secret"` field in the json body still works but is deprecated. urls must be `https://` or `rtmp://`, bodies are capped at 8 KB, and requests with a non-loopback `Host` header are rejected while bound to loopback. full details: [CONFIGURATION.md](CONFIGURATION.md#tv-webhook-request-format).

## quotes

the bot can watch a configured quotes channel (`QUOTES_ID`), back up its messages to `quotes.txt`, and return a random saved quote. new messages in that channel are added as they arrive; edits and deletions trigger a full re-backup. `/backup_teekkari_quotes` runs a full backup on demand and `/random_quote` posts a random line. quote persistence is isolated in `quotes.py`. `quotes.txt` is written to the bot's working directory.

**quote guesser:** with `QUOTE_GUESSER_ENABLED=true` (and the web ui enabled), the web ui shows a daily game. everyone gets the same attributed quote each day (lines in `quotes.txt` ending in ` - Author`) and four possible authors. there are three tries worth 9, 6 and 3 points, and a leaderboard. scores and history are stored in `quote_guesser_data.json`. admins also get an unlimited practice mode (the `∞` button) that does not affect scores.

## diagnostics and deployment

startup diagnostics check dependency versions, voice-stack requirements, write access, ffmpeg availability, youtube javascript runtime availability, disk space, and quote file access. deployment examples include a shell launcher and a systemd unit that append logs to `output.log`. see [INSTALL.md](INSTALL.md) and [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

if startup reports `No deno or node executable found in PATH`, the bot can still start, but youtube extraction may miss formats. install Deno or Node on the host and make sure the same executable is visible to the process that launches `main.py`. for systemd deployments, that usually means adding the Deno or Node bin directory to the unit's `Environment=PATH=...` line before restarting the service.
