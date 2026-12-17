# Spotify import

`/spotify import` turns a public Spotify playlist into a bot playlist by
matching each track to YouTube.

## Setup

Enabled by default (`SPOTIFY_ENABLED=true`). No Spotify developer account is
needed: public playlists are read from the `open.spotify.com` page. The Python
packages it uses (`ytmusicapi`, `rapidfuzz`, and `spotipy` for the optional API
fallback) are in `requirements.txt` and are installed automatically at startup
if missing.

Optional: set `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET` to use the
official Spotify Web API as a fallback when page scraping fails.

Users in the `noplaylistcreate` group cannot use these commands.

## Commands

| Command | Purpose |
| --- | --- |
| `/spotify import <url> [name] [auto]` | `url` is a playlist link, a `spotify:playlist:...` URI or a bare ID. `name` overrides the playlist name. `auto:true` imports only confident matches without review. |
| `/spotify status` | Progress of your active import: pending, accepted, skipped, time left. |

Albums and single tracks are not supported, only playlists.

## How matching works

For each Spotify track the bot searches YouTube Music (up to 5 candidates) and
scores each candidate:

| Component | Weight |
| --- | --- |
| Title similarity | 40 % |
| Artist similarity | 30 % |
| Duration match | 20 % |
| Result type (official audio, music video, upload) | 10 % |

Text is normalized first (accents, featured-artist notes, "official"/"lyrics"
suffixes, extra whitespace) and compared with fuzzy matching.

| Best score | Outcome |
| --- | --- |
| ≥ 0.82 | Accepted automatically. |
| 0.50 – 0.82 | Manual review, marked 🟡. |
| 0.30 – 0.50 | Manual review, marked 🔴. |
| < 0.30 / no candidate | Discarded; reported as unmatched. |

## Reviewing

After processing, the bot posts a summary with reaction controls:

| Reaction | Action |
| --- | --- |
| ✅ | Accept the auto-accepted tracks and save now, skipping uncertain ones. |
| 🚫 | Accept the auto-accepted tracks and discard the uncertain ones. |
| 🔍 | Step through each uncertain track. |

During per-track review:

| Reaction | Action |
| --- | --- |
| 👍 | Accept this match. |
| 👎 | Skip this track. |
| 🔄 | Try the next YouTube result. |
| ⏭️ | Skip the remaining uncertain tracks and finish. |

Only the user who started the import can interact with it. The session expires
after 10 minutes. The result is a normal playlist (see [[Playlists]]).

The [[Web UI]] has a Spotify search panel that runs the same matching and adds
results to a playlist.

## Troubleshooting

- `That doesn't look like a Spotify playlist URL.`: use a playlist link, URI or
  ID.
- No tracks found: the playlist must be public. Try setting the API credentials
  as a fallback, and check the log for
  `Spotify module: required packages still missing`.

More in [[Troubleshooting]].
