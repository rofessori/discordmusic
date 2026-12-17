# Installation

This guide covers a fresh install, the setup wizard, running the bot as a
service, and updating. For every configuration option see
[CONFIGURATION.md](CONFIGURATION.md).

- [1. Requirements](#1-requirements)
- [2. Create the Discord application](#2-create-the-discord-application)
- [3. Install system packages](#3-install-system-packages)
- [4. Get the code](#4-get-the-code)
- [5. Run the setup wizard](#5-run-the-setup-wizard)
- [6. Manual setup (without the wizard)](#6-manual-setup-without-the-wizard)
- [7. Running the bot](#7-running-the-bot)
- [8. Updating](#8-updating)

## 1. Requirements

| Component | Notes |
| --- | --- |
| Python **3.10 or newer** | The pinned `yt-dlp` and the web UI code need 3.10+. |
| `ffmpeg` | Must be on `PATH` for the bot process. Without it nothing plays. |
| `libopus` | Used by discord.py to encode voice. Usually installed together with ffmpeg on Linux; on macOS install `opus` with Homebrew. |
| Deno (recommended) or Node.js 20+ | yt-dlp uses a JavaScript runtime, together with the `yt-dlp-ejs` package, to solve YouTube's player challenges. Without one the bot starts but some videos fail or miss formats. |
| A Discord bot token | See step 2. |
| Optional: `screen` | The setup wizard can start the bot in a detached `screen` session. |
| Optional: `cloudflared` | Only for the web UI quick tunnel. Downloaded automatically when missing. |

Python packages are listed in `requirements.txt` (discord.py with voice support,
`davey`, PyNaCl, yt-dlp, yt-dlp-ejs, python-dotenv, aiohttp, plus FastAPI/uvicorn
for the web UI and spotipy/ytmusicapi/rapidfuzz for Spotify import).

**Supported platforms:** Linux is the primary target (with an example systemd
unit). macOS works for running the bot directly or in `screen`. Native Windows is
not supported by the helper scripts (they assume a `venv/bin/` layout and bash);
use WSL2 on Windows and follow the Linux instructions.

## 2. Create the Discord application

1. Open the [Discord Developer Portal](https://discord.com/developers/applications)
   and click **New Application**.
2. Go to **Bot**:
   - Click **Reset Token** and copy the token. This is your `BOT_TOKEN`. Keep it
     secret; anyone with it controls the bot.
   - Under **Privileged Gateway Intents**, enable **Message Content Intent**.
     The bot requests it (it is needed for the guided playlist flow, which reads
     your replies, and for the quote backup). If it is not enabled, login fails
     with a `PrivilegedIntentsRequired` error. The Server Members and Presence
     intents are not needed.
3. Go to **OAuth2 → URL Generator**:
   - Scopes: `bot` and `applications.commands`.
   - Bot permissions: View Channels, Send Messages, Embed Links, Attach Files,
     Read Message History, Use External Emojis, Add Reactions, Connect, Speak.
     Add **Manage Messages** if you want the bot to be able to remove other
     users' reactions on its control messages.
   - Open the generated URL and add the bot to your server.
4. In Discord, enable **Developer Mode** (User Settings → Advanced) so you can
   copy IDs:
   - right-click the server icon → **Copy Server ID** → `MY_GUILD`
   - right-click your name → **Copy User ID** → `ADMIN_USER_ID`
   - optional: Server Settings → Roles → right-click a role → **Copy Role ID** →
     `ADMIN_ROLE_ID`
   - optional: right-click a channel → **Copy Channel ID** → `QUOTES_ID`

The bot syncs its slash commands to the one guild in `MY_GUILD` when it starts.

## 3. Install system packages

### Debian / Ubuntu

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip ffmpeg libopus0 git
# JavaScript runtime for yt-dlp (Deno):
curl -fsSL https://deno.land/install.sh | sh
export PATH="$HOME/.deno/bin:$PATH"
deno --version
```

Fedora: `sudo dnf install python3 ffmpeg opus git` (ffmpeg may need RPM Fusion).
Arch: `sudo pacman -S python ffmpeg opus git deno`.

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

## 4. Get the code

```bash
git clone https://github.com/rofessori/discordmusic.git
cd discordmusic
```

Run the bot from this directory. Some files (for example `quotes.txt`) are
opened relative to the current working directory.

## 5. Run the setup wizard

```bash
python3 setup_assistant.py
```

The wizard uses only the Python standard library, so it works before the
virtual environment exists. Its main menu:

| Option | What it does |
| --- | --- |
| 1 discord setup | First-time setup (below). |
| 2 web ui | Secret key, public URL and bind address for the web UI. |
| 3 tv / live stream | Default stream URL, webhook secret/port, reconnect limits. |
| 4 spotify import | Optional Spotify API credentials. |
| 5 update dependencies | Runs `pip install -r requirements.txt` in the venv. |
| 6 health check | Shows which settings are present (secrets are masked). |

Other flags: `--setup` jumps straight to Discord setup, `--self-test` runs the
wizard's internal checks.

**First-time setup** walks you through:

1. **Guided or quick mode.** Guided explains each Developer Portal step; quick
   just asks for the values.
2. **Bot token** (input is hidden), **your user ID**, **admin role** (role name,
   optional role-name fallback, optional role ID), optional **quotes channel**
   (`skip` disables it), and the **server ID**.
3. **Invite reminder** with the permissions listed in step 2 above.
4. **Recap** with secrets masked, then it writes `.env` with file mode `0600`
   (an existing `.env` is copied to `.env.backup` first) and creates a
   placeholder-only `.env.example` if one does not exist.
5. **Auto-configuration** of `WEBUI_ENABLED=true`, a generated
   `WEBUI_SECRET_KEY`, `WEBUI_CLOUDFLARED_AUTO=true` and `SPOTIFY_ENABLED=true`
   (only for keys that are not already set). Edit `.env` afterwards if you do not
   want the web UI or its public tunnel; see
   [SECURITY-HARDENING.md](SECURITY-HARDENING.md#web-ui).
6. **Dependencies:** creates `venv/` and installs `requirements.txt`.
7. **screen:** offers to install `screen` (apt/dnf/pacman/Homebrew) and start the
   bot in a detached session named `bot`.
8. **systemd (Linux only):** optionally installs and starts
   `discordmusicbot.service`.

Progress is saved in `setup.tmp` (private file mode) so an interrupted setup can
be resumed. It is removed when setup finishes.

## 6. Manual setup (without the wizard)

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Create `.env` (see [CONFIGURATION.md](CONFIGURATION.md#example-env)) and lock it
down:

```bash
chmod 600 .env
```

The minimum is `BOT_TOKEN`, `MY_GUILD` and one of `ADMIN_USER_ID` /
`ADMIN_ROLE_ID`.

## 7. Running the bot

### In the foreground

```bash
source venv/bin/activate
python main.py
```

On startup the bot logs a short diagnostics report (discord.py and yt-dlp
versions, `yt-dlp-ejs`, JavaScript runtime, ffmpeg, write access, disk space).
Blocking problems stop the bot with
`Startup aborted due to blocking configuration errors.`; see
[TROUBLESHOOTING.md](TROUBLESHOOTING.md). When you see `Synced N command(s)` the
slash commands are registered.

### With the start/stop scripts

```bash
cp start.sh.example start.sh
cp stop.sh.example stop.sh
chmod +x start.sh stop.sh
./start.sh     # starts main.py in the background, logs to output.log, PID in botti.pid
./stop.sh      # sends SIGTERM and waits up to 10 seconds
tail -f output.log
```

### In screen

```bash
screen -S bot -dm venv/bin/python main.py
screen -r -D bot      # attach; detach again with Ctrl-a, then d
```

### As a systemd service (Linux)

The wizard can install the unit for you. To do it by hand, copy
`bot.service.example`, replace `YOURNAME` and every `EXAMPLE` with your user and
the absolute project path, and install it:

```bash
cp bot.service.example discordmusicbot.service
$EDITOR discordmusicbot.service
sudo cp discordmusicbot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now discordmusicbot.service
journalctl -u discordmusicbot.service -f   # or: tail -f output.log
```

Notes on the unit:

- `Environment=PATH=...` must include the directory of `deno` or `node`
  (for a per-user Deno install that is `/home/<user>/.deno/bin`).
- Logs (stdout and stderr) are appended to `output.log` in the project
  directory.
- `Restart=on-failure` is what brings the bot back after `/reboot`: the command
  exits with a non-zero status on purpose. When the bot runs without a
  supervisor (foreground, `screen`, `start.sh`), `/reboot` just stops it.
- The unit enables some systemd sandboxing (`ProtectSystem=full`,
  `ProtectHome=true`, `ReadWritePaths=<project>`). If the project lives under
  `/home`, `ReadWritePaths` makes it writable again; anything else the bot needs
  to write must be listed there too.

Only one copy of the bot should run at a time. On startup the bot reads
`discordmusic.pid` and stops an older instance that is still running.

## 8. Updating

```bash
cd discordmusic
git pull
source venv/bin/activate
pip install --upgrade -r requirements.txt
sudo systemctl restart discordmusicbot.service   # or ./stop.sh && ./start.sh
```

`python3 update.py` runs an interactive updater: it checks the virtual
environment, updates dependencies, checks `.env` and offers to review web UI and
TV settings. `python3 update.py --check` only reports and changes nothing. The
setup wizard's option 5 does the dependency update as well.

Keep `yt-dlp` current. YouTube changes often and old versions stop working; the
bot refuses to start with a yt-dlp older than the minimum built into `main.py`.
If the pinned version in `requirements.txt` has fallen behind, upgrading only
yt-dlp is usually safe:

```bash
pip install --upgrade yt-dlp yt-dlp-ejs
```
