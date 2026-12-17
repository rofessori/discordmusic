# discordmusic

A self-hosted Discord music bot for a single server. It plays audio from YouTube
in voice channels, with a queue, saved playlists, per-user favorites, a web UI,
Spotify playlist import, an optional live-stream module and a few quote
utilities.

Everything runs on your own machine: one Python process, your own bot token, and
local files for playlists and cache.

## Features

- **Playback**: `/play` with YouTube links, YouTube playlist links or plain
  search text. Queue management (`/enqueue`, `/playtop`, `/queuefirst`,
  `/queue`), skip/stop/pause/resume, repeat, 0.1x–2x speed, and a now-playing
  message with reaction controls (⭐ ◀️ ⏸️ ▶️ 🔂 📜).
- **Fair use in shared servers**: voice votes for skip/stop/volume, a 50 %
  volume safety cap, per-user restriction groups (`nodownload`, `noskip`, …) and
  queue limits for non-admins.
- **Playlists and favorites**: saved playlists with owners, managers, public or
  private visibility, locking and soft delete with rescue; per-user favorites
  via the ⭐ reaction.
- **Download or stream**: audio is cached locally for stable playback (with size
  caps and automatic cleanup), or streamed directly in stream-only mode.
- **Web UI** (optional): personal, short-lived links from `/webui` to browse and
  edit playlists, view the queue, manage favorites and, for admins, view status
  and logs. Can be published through a Cloudflare quick tunnel automatically.
- **Spotify import** (optional): `/spotify import` matches a public Spotify
  playlist to YouTube with a confidence score and an interactive review.
- **Live stream / TV module** (optional): admins can play HLS, RTMP, HTTP or
  YouTube live streams into voice, with automatic reconnects.
- **Quotes**: back up a quotes channel, post random quotes, and an optional
  daily "who said it?" game in the web UI.
- **Operator tools**: interactive setup wizard, updater and health check,
  startup diagnostics, `/status`, `/config show` and audit logs.

## Requirements

- Python **3.10+**
- **ffmpeg** and **libopus** on the host
- **Deno** (recommended) or **Node.js 20+** on `PATH`, used by yt-dlp for
  YouTube's JavaScript challenges
- A Discord application with a bot token and the **Message Content** intent
  enabled
- Linux or macOS (on Windows, use WSL2)

## Quick start

```bash
git clone https://github.com/rofessori/discordmusic.git
cd discordmusic
python3 setup_assistant.py
```

The setup wizard asks for your bot token and IDs, writes `.env`, creates the
virtual environment, installs dependencies and can start the bot in `screen` or
install a systemd service.

Manual alternative:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# create .env with at least BOT_TOKEN, MY_GUILD and ADMIN_USER_ID, then:
chmod 600 .env
python main.py
```

Then run `/help` in your server.

## Documentation

| Document | Contents |
| --- | --- |
| [docs/INSTALL.md](docs/INSTALL.md) | Full install guide: Discord app setup, system packages, setup wizard, systemd, updating. |
| [docs/CONFIGURATION.md](docs/CONFIGURATION.md) | Every environment variable with defaults, plus runtime files. |
| [docs/COMMANDS.md](docs/COMMANDS.md) | Slash command and reaction reference. |
| [docs/FEATURES.md](docs/FEATURES.md) | How playback, caching, playlists, favorites, the web UI and the other modules behave. |
| [docs/SECURITY-HARDENING.md](docs/SECURITY-HARDENING.md) | Running the bot safely: secrets, network exposure, admin roles, updates. |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Common errors and how to fix them. |
| [RECENT_UPDATES.md](RECENT_UPDATES.md) | User-facing summary shown by `/whatsnew`. |
| [bugsplat-changelog.md](bugsplat-changelog.md) | Changelog of fixes and changes. |
| [SECURITY.md](SECURITY.md) | How to report a vulnerability. |

## Project layout

```text
main.py               bot entry point (commands, playback, playlists, admin tools)
quotes.py             quote storage helpers
modules/              optional modules: spotify_import, tv_stream, quote_guesser, update
webui/                web UI (FastAPI server, session store, single-page frontend)
setup_assistant.py    interactive setup wizard (stdlib only)
update.py             updater and health check (stdlib only)
bot.service.example   systemd unit template
start.sh.example      background start script
stop.sh.example       stop script
```

The root-level `spotify_import.py`, `tv_stream.py`, `quote_guesser.py` are
older copies kept as import fallbacks for the `modules/` versions.

## License

[CC BY-NC-SA 4.0](LICENSE).

## Credit

Original code by **@alwayslati**, maintained and extended by rofessori.
