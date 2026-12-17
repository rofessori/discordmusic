# Playlists and favorites

Playlists are stored locally as metadata only, under
`playlists/<safe-name>-<id>/metadata.json`. Audio never lives in `playlists/`;
it is cached in `cache/` like any other track.

## Creating playlists

| Command | Result |
| --- | --- |
| `/playlist new` | Guided flow: the bot asks for a name, then accepts YouTube video or playlist links. Finish with `done`, `finish`, `valmis`, `loppu` or `stop`. Nothing is saved until you finish. |
| `/playlist new <name> [visibility]` | Empty private or public playlist. |
| `/playlist new <name> current` | Playlist from the upcoming queue, created immediately; a short add-more flow stays open. `currentqueue` and `jono` are aliases. |
| `/spotify import <url>` | From a Spotify playlist. See [[Spotify Import]]. |

The guided flow reads your chat replies, which is why the bot needs the Message
Content intent. Per session it accepts up to `MAX_PLAYLIST_TRACKS` tracks and
`MAX_URLS_PER_MESSAGE` links per message (see [[Configuration]]).

Users in the `noplaylistcreate` group cannot create or import playlists.

## Playing

- `/playlist play <name>` or `/play playlist:name` starts the playlist, or
  queues it if something is playing.
- `/enqueue playlist:name` / `/q playlist:name` queue it.
- `/queuefirst playlist:name` moves it to the front.
- Exact names work without the `playlist:` prefix.

## Browsing and editing

| Command | Purpose |
| --- | --- |
| `/playlist list` | Your playlists first, then visible public ones (◀️/▶️ pages). |
| `/playlist show <name>` | Read-only details. |
| `/playlist edit <name>` | Editable details and song pages. |
| `/playlist add <playlist>` | Add the current song; or `queue <position>`; or `url <youtube url>` (video or playlist). |
| `/playlist fill current <playlist>` | Add queued songs that are not already in the playlist. |
| `/playlist removesong <playlist> <position>` | Remove one song. |
| `/playlist move <playlist> <from> <to>` | Reorder. |
| `/playlist rename <playlist> <new_name>` | Rename (owner or manager). |

Only the newest playlist view remains interactive.

## Ownership and permissions

- Each playlist has an **owner**, optional **managers** and a **visibility**
  (private or public).
- Owners add managers with `/playlist addmod <playlist> <user>`.
- `/playlist lock <playlist> <locked>` stops managers from editing (owner or
  admin).
- Admins can edit anyone's playlist; they are asked to confirm unless they pass
  `-force`.

## Removing and rescuing

- `/playlist remove <name>` (alias `delete`) asks for confirmation, then marks
  the playlist deleted. It can be restored for **600 seconds**.
- `/playlist rescue` lists your removed playlists still in the grace window;
  `/playlist rescue <name>` restores one (owner or admin).
- Admins can remove immediately with `-now`; `-now -force` also skips the
  confirmation.
- Create, remove and rescue events are appended to `playlists-blackbox.json`.

The [[Web UI]] can create playlists and edit tracks and managers, but cannot
delete or rename playlists.

## Cache policy (admin)

| Mode | Behaviour |
| --- | --- |
| `streaming` | Never cache playlist tracks. |
| `bounded` (global default) | Start or queue immediately, then warm the cache in the background for up to the first 15 tracks or 3 GB; the rest streams. |
| `keep_cached` | Keep the playlist's audio cached. |
| `follow_global` | Per-playlist only: use the global mode. |

- `/playlist cacheglobal <mode> [force]` sets the global default;
  `force:true` makes playlists ignore their own mode.
- `/playlist cachemode <playlist> <mode>` overrides one playlist.
- `/playlist predownload <playlist>` permanently caches a playlist as
  `cache/plst-<cache-key>.<ext>`. Disabled unless
  `PLAYLIST_PREDOWNLOAD_ENABLED=true`.

## Favorites

Favorites are a special per-user playlist stored in
`playlists/favorites-<user-id>/metadata.json`.

- React ⭐ on the now-playing message to add the current song; react again to
  remove it. Duplicates are detected by YouTube ID.
- Favorites are **private** by default. `/favorites privacy public` lets others
  use `/favorites play <user>`, `/favorites list <user>` or
  `/play -favorites username`.
- `/favorites status` shows your visibility, count, cache eligibility and
  restriction groups.
- Up to 100 favorites per user are supported.

Privacy is a social setting, not strong secrecy: admins can play private
favorites after a confirmation prompt, and anyone with filesystem access can
read the metadata.

### Favorites autocache (admin)

Off by default. `/favorites cacheglobal <enabled> [max_gb] [per_user_tracks]`
sets the global policy (cap 6 GiB, default 30 tracks per user per pass) and
`/favorites cacheuser <user> <enabled>` allows or denies one user. The cache pass
is round-robin across users so one user cannot fill the whole cap. Users in
`nodownload` are never cached.
