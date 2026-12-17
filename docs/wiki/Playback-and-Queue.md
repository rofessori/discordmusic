# Playback and queue

The bot resolves YouTube links, YouTube playlist links, saved playlists,
favorites or plain search text with `yt-dlp` and plays audio through `ffmpeg`.
The queue lives in memory.

## What `/play` accepts

| Input | Behaviour |
| --- | --- |
| YouTube video link | Plays or queues that video. |
| YouTube playlist link | Expanded into one playlist block, up to `MAX_PLAYLIST_TRACKS` (default 100). A watch link with both `v=` and `list=` starts from the selected video. |
| Search text | First playable YouTube result. If the first result is unavailable, a few fallback results are tried. |
| `playlist:name` or an exact playlist name | Starts or queues a saved playlist. See [[Playlists]]. |
| `-favorites username` | Plays a user's public favorites. |
| `last` (also `play:last`, `/play:last`) | Restores the session saved by auto-leave. |

Links to other sites, local addresses and private-network addresses are
rejected before yt-dlp runs. This is deliberate (see [[Security Hardening]]).

Options:

- `repeat` or a trailing `-repeat <count>` repeats a single track. Counts up to
  20 queue explicit repeats; larger values turn on repeat-one until it is
  switched off.
- `speed` or a trailing `--speed:<number>` sets 0.1x–2x for users allowed to
  change speed (admins, the `playspeed` group, or everyone when an admin enables
  `/playspeedaccess`).
- `show_download_log:true` shows an editable progress log for this request
  (voice join, metadata, cache lookup, download progress, ffmpeg start). Local
  absolute paths are never shown.

## Queue commands

- `/enqueue` / `/q` add to the end; `/playtop` adds to the front.
- `/queuefirst` / `/qfirst` move an existing queued item, saved playlist or
  YouTube playlist block to the front.
- `/queue links:true` shows YouTube URLs unless an admin ran `/disablelinks`.
- `/getqueue` lists every song requested this session with its state (playing,
  queued, played, removed).
- While a playlist is playing, normal requests go after the playlist block. For
  non-admins, a 👍/👎 prompt to move the song next appears only when voice
  votes are on and at least three people are in voice.
- Non-admins can queue at most 50 songs.

## Now-playing controls

The now-playing message shows the title and URL and carries reaction controls:

| Reaction | Action |
| --- | --- |
| ⭐ | Toggle the song in your favorites. |
| ◀️ | Vote to replay the previous track. |
| ⏸️ | Pause or resume. |
| ▶️ | Vote to skip. |
| 🔂 | Toggle repeat-one. |
| 📜 | Show or hide the queue above the now-playing block. |

The bot edits the latest now-playing message when nothing has been posted after
it; otherwise it sends a new one and removes the controls from the old one.
`/nowplaying` reposts the controls (with a per-channel cooldown for non-admins).

## Voice votes and fair use

- `/skip`, `/stop`, `/volume`, previous-track and some repeat-off toggles are
  votes for non-admins. Quorum is 50 % of the human members in the bot's voice
  channel, rounded up. Admins bypass votes.
- Admins can turn voice votes off in `/config show`; then same-channel users act
  directly, but restriction groups still apply.
- Repeat-off via 🔂 is instant, except after two other recent repeat-off toggles
  on the same song, when it becomes a vote.
- Users must be in the bot's voice channel for playback-affecting commands and
  reactions, unless they are admins.

### Volume

The bot starts at 20 %. `/volume`, `/volume_session` and `/volume_default` are
capped at 50 % for ear safety. Admins can go above that deliberately with
`/volume_force` (optionally saving it as the channel default in
`channel-volume-config.json`).

### Restriction groups

Admins assign groups with `/usergroup add <user> <group>`; users see their own
with `/permissions`. Stored in `user-permissions.json`.

| Group | Effect |
| --- | --- |
| `nodownload` | Requests always stream; no favorites cache for the user. |
| `novolumechange` | Blocks `/volume`. |
| `noplaylistcreate` | Blocks playlist creation, queue import and Spotify import. |
| `noqueueskip` | Blocks `/playtop` during playback and `/queuefirst` / `/qfirst`. |
| `noskip` | Blocks `/skip`, skip reactions and skip votes. |
| `norepeat` | Blocks repeat reactions and `/play repeat`. |
| `playspeed` | Grants speed controls when speed is not open to everyone. |

## Download-and-play vs stream-only

**Download mode** (default) downloads audio to `cache/` before playback, with
metadata in `downloads.json`. Playback then reads from disk, which is more
stable than a live stream for the whole song.

- Cached files are reused for repeat requests.
- File names are derived from a cache key (URL-safe base64 of the canonical
  watch URL), never from titles or user input.
- Played files are deleted after `DOWNLOAD_DELETE_DELAY_SECONDS` (default 600;
  admins can change it with `/setdeletetime`). Files older than one hour are
  removed on startup.
- Hard cache cap 20 GB; downloads are refused below 512 MB free disk. When a
  limit is hit, playback falls back to streaming.
- Admins are asked to confirm unusually large downloads.

**Stream-only mode** (`/toggledownload`) asks yt-dlp for a direct stream URL and
skips the cache. It uses no disk space, but playback depends on the remote
stream staying healthy.

Admin cache tools: `/cachestatus`, `/cachequeue`, `/purgecache`, `/purgequeue`.
Playlist cache policy is described in [[Playlists]].

## Auto-leave and recovery

- `/autoleave <enabled> [delay_seconds]`: when the bot is alone in voice for the
  delay, it saves the current song and queue to `last_session_queue.tmp.json`
  and leaves. Restore with `/play` and the value `last`. Stale or legacy files
  are rejected.
- `/restorequeue` (admin) restores a queue after an accidental `/clear_queue`, or
  the queue saved to `queue_backup.json` by `/reboot`. Both are time-limited.

## Status and logs

- `/status` (admin) views: `latest` (runtime plus latest request), `play`
  (codec, bitrate, duration, cache, speed, queue, voice; can be made public in
  `/config show`), `session` (request history) and `commands` (last five slash
  commands). This audit is in memory only.
- `/togglelog` modes: `download` (progress messages in Discord), `debug` (DEBUG
  logging too), `admin` / `all` (larger operation trail), `normal`, `off`.
- Impactful actions are appended to `runtime-audit.json` and
  `queue-blackbox.json`.
- The bot's Discord presence shows the current song, or `/play (yt-link)` when
  idle.
