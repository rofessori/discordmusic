# Commands

All commands are slash commands synced to the guild in `MY_GUILD`. Every root
command has a manpage-style help page in Discord: `/help command:<name>` (for
example `/help command:play`). `/help topic:all` lists everything that is
registered.

"Admin" below means a user matched by `ADMIN_USER_ID` or `ADMIN_ROLE_ID`
(see [[Configuration]]). Playback-affecting commands require you to be in the
bot's voice channel unless you are an admin.

## Playback

Details: [[Playback and Queue]].

| Command | Purpose |
| --- | --- |
| `/join` | Join your voice channel. |
| `/play <query> [repeat] [speed] [show_download_log]` | Play a YouTube link, YouTube playlist link, search text, `playlist:name` or `-favorites username`; queues if something is playing. |
| `/play` with `last` | Restore the last auto-saved session after auto-leave. |
| `/playtop <query>` | Add a track or YouTube playlist to the front of the queue. |
| `/enqueue <query>` (alias `/q`) | Add to the end of the queue. |
| `/queue [links]` (alias `/queuelist`) | Show upcoming songs. |
| `/queuefirst <position or playlist>` (alias `/qfirst`) | Move a queued item to the front. |
| `/skip`, `/stop` | Vote to skip, or to stop and disconnect. |
| `/pause`, `/resume` | Pause or resume. |
| `/volume <1-50>` | Vote to set the volume (capped at 50 %). |
| `/now` (alias `/nytsoi`), `/nowplaying` | Show the current song; repost the now-playing controls. |
| `/getqueue` | Every song requested this session and its state. |
| `/whatsnew` | Recent update summary. |
| `/permissions` | Your own restriction groups. |

Now-playing reactions: ⭐ favorite, ◀️ previous, ⏸️ pause/resume, ▶️ next,
🔂 repeat-one, 📜 show queue. See [Now-playing controls](Playback-and-Queue#now-playing-controls).

## Playlists and favorites

Details: [[Playlists]].

| Command | Purpose |
| --- | --- |
| `/playlist list`, `show`, `play`, `edit` | Browse, inspect, play and edit playlists. |
| `/playlist new [name] [visibility\|current]` | Guided creation, empty playlist, or from the current queue. |
| `/playlist add`, `fill current`, `removesong`, `move` | Change tracks. |
| `/playlist rename`, `addmod`, `lock` | Ownership and management. |
| `/playlist remove` (alias `delete`), `rescue` | Soft delete and restore within 600 seconds. |
| `/playlist cachemode`, `cacheglobal`, `predownload` | Cache policy (admin). |
| `/favorites play`, `list`, `privacy`, `status` | Per-user favorites. |
| `/favorites cacheuser`, `cacheglobal` | Favorites autocache (admin). |

## Spotify

Details: [[Spotify Import]]. Requires `SPOTIFY_ENABLED=true` (default).

| Command | Purpose |
| --- | --- |
| `/spotify import <url> [name] [auto]` | Import a public Spotify playlist as a bot playlist. |
| `/spotify status` | Progress of your current import. |

## Live streams

Details: [[Live TV and Streams]]. Admin only; requires `TV_ENABLED=true`.

| Command | Purpose |
| --- | --- |
| `/tv start [url]` | Start a live stream in your voice channel. |
| `/tv stop` | Stop the stream and disconnect. |
| `/tv update <url>` | Swap in a new stream URL. |

## Quotes

Details: [[Quotes and Quote Guesser]].

| Command | Purpose |
| --- | --- |
| `/backup_teekkari_quotes` | Back up the configured quotes channel to `quotes.txt`. |
| `/random_quote` | Post a random saved quote. |

## Web UI

Details: [[Web UI]].

| Command | Purpose |
| --- | --- |
| `/webui` | Get a private, short-lived link to the web UI. |

## Admin

| Command | Purpose |
| --- | --- |
| `/clear_queue` | Clear the queue (same voice channel required for non-admins; admins may also delete files). |
| `/restorequeue` | Restore a recently cleared queue or one saved by `/reboot`. |
| `/purgequeue` | Delete downloaded files of queued songs, keep the queue. |
| `/cachequeue [include_current]` | Cache the current song and upcoming queue now. |
| `/cachestatus`, `/purgecache` | Inspect and clean `cache/`. |
| `/toggledownload` | Switch between download-and-play and stream-only. |
| `/togglelog [mode]` | Logging and in-Discord download logs. |
| `/disablelinks` | Toggle YouTube links in queue displays. |
| `/volume_session`, `/volume_default`, `/volume_force` | Session volume, channel default, bypass the 50 % cap. |
| `/autoleave <enabled> [delay_seconds]` | Save and leave when alone in voice. |
| `/setdeletetime <seconds>` | Delay before played files are deleted. |
| `/reboot` | Save the queue and restart (needs a supervisor, see [[Running as a Service]]). |
| `/adminjoin [channel_name] [user]` | Move the bot to a channel or user (hidden from `/help`). |
| `/status [view]` | Runtime diagnostics: `latest`, `play`, `session`, `commands`. |
| `/config show` | Reaction-toggle panel for runtime settings. |
| `/userstats <user>` | One user's groups, favorites, playlists and recent requests. |
| `/usergroup add\|remove\|list` | Restriction groups. |
| `/playspeed <speed>`, `/playspeedaccess <enabled>` | Speed control and who may use it. |
| `/nowplayingcooldown <seconds>` | Non-admin cooldown for `/nowplaying`. |

## Help

| Command | Purpose |
| --- | --- |
| `/help` | Compact summary; react 📖 to expand, ◀️/▶️ to page. |
| `/help topic:all` | Every registered command and subcommand. |
| `/help command:<command>` | Manpage for one command, e.g. `/help command:purgecache`. |
| `/help topic:playlists` | Playlist quick start. |
| `/help command:playlist <subcommand>` | Playlist subcommand help, e.g. `/help command:playlist new`. |

The full reference with every option is also kept in the repository as
[docs/COMMANDS.md](https://github.com/rofessori/discordmusic/blob/main/docs/COMMANDS.md).
