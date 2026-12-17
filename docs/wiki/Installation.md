# Installation

This page covers requirements, system packages and getting the code. After that,
continue with [[Discord Application Setup]] and the [[Setup Wizard]].

## Requirements

| Component | Notes |
| --- | --- |
| Python **3.10 or newer** | The pinned `yt-dlp` and the web UI code need 3.10+. |
| `ffmpeg` | Must be on the `PATH` of the bot process. Without it nothing plays. |
| `libopus` | Used by discord.py to encode voice. On macOS install `opus` with Homebrew. |
| Deno (recommended) or Node.js 20+ | yt-dlp uses a JavaScript runtime, together with the `yt-dlp-ejs` package, to solve YouTube's player challenges. Without one the bot starts but some videos fail or miss formats. |
| A Discord bot token | See [[Discord Application Setup]]. |
| Optional: `screen` | The setup wizard can start the bot in a detached `screen` session. |
| Optional: `cloudflared` | Only for the web UI quick tunnel. Downloaded automatically when missing. |

Python packages come from `requirements.txt`: discord.py with voice support,
`davey`, PyNaCl, yt-dlp, yt-dlp-ejs, python-dotenv and aiohttp, plus
FastAPI/uvicorn for the web UI and spotipy/ytmusicapi/rapidfuzz for Spotify
import.

**Platforms:** Linux is the primary target (an example systemd unit is
included). macOS works for running the bot directly or in `screen`. Native
Windows is not supported by the helper scripts (they assume `venv/bin/` and
bash); use WSL2 and follow the Linux steps.

## Install system packages

### Debian / Ubuntu

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip ffmpeg libopus0 git
# JavaScript runtime for yt-dlp (Deno):
curl -fsSL https://deno.land/install.sh | sh
export PATH="$HOME/.deno/bin:$PATH"
```

### Fedora

```bash
sudo dnf install python3 ffmpeg opus git   # ffmpeg may need RPM Fusion
```

Install Deno with the script above or use Node.js 20+.

### Arch

```bash
sudo pacman -S python ffmpeg opus git deno
```

### macOS (Homebrew)

```bash
brew install python ffmpeg opus deno git
```

### Check

```bash
python3 --version   # 3.10+
ffmpeg -version
deno --version      # or: node --version (20+)
```

## Get the code

```bash
git clone https://github.com/rofessori/discordmusic.git
cd discordmusic
```

Always run the bot from this directory. Some files (for example `quotes.txt`)
are opened relative to the current working directory.

## Configure

The quickest path is the [[Setup Wizard]]:

```bash
python3 setup_assistant.py
```

### Manual setup (without the wizard)

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Create `.env` next to `main.py` (see the example in [[Configuration]]) and lock
it down:

```bash
chmod 600 .env
```

The minimum is `BOT_TOKEN`, `MY_GUILD` and one of `ADMIN_USER_ID` /
`ADMIN_ROLE_ID`.

## First start

```bash
source venv/bin/activate
python main.py
```

On startup the bot logs a diagnostics report (discord.py and yt-dlp versions,
`yt-dlp-ejs`, JavaScript runtime, ffmpeg, write access, disk space). Blocking
problems stop it with `Startup aborted due to blocking configuration errors.`
(see [[Troubleshooting]]). When the log shows `Synced N command(s)`, the slash
commands are registered and you can run `/help` in your server.

Next: [[Running as a Service]] to keep it running, and [[Security Hardening]]
before you enable anything network-facing.
