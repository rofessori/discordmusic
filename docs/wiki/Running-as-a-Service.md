# Running as a service

Pick one way to run the bot and use only that one. On startup the bot reads
`discordmusic.pid` and stops an older instance that is still running, so two
supervisors for the same directory will keep killing each other's copy.

## Foreground

```bash
source venv/bin/activate
python main.py
```

Good for a first test. Stop with Ctrl-C.

## Start/stop scripts

```bash
cp start.sh.example start.sh
cp stop.sh.example stop.sh
chmod +x start.sh stop.sh
./start.sh     # background start, logs to output.log, PID in botti.pid
./stop.sh      # sends SIGTERM and waits up to 10 seconds
tail -f output.log
```

## screen

```bash
screen -S bot -dm venv/bin/python main.py
screen -r -D bot      # attach; detach with Ctrl-a, then d
```

The [[Setup Wizard]] can do this for you.

## systemd (Linux, recommended)

The setup wizard can install the unit. To do it by hand, copy
`bot.service.example`, replace `YOURNAME` and every `EXAMPLE` with the service
user and the absolute project path, then install it:

```bash
cp bot.service.example discordmusicbot.service
$EDITOR discordmusicbot.service
sudo cp discordmusicbot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now discordmusicbot.service
journalctl -u discordmusicbot.service -f   # or: tail -f output.log
```

What the example unit does:

| Setting | Why |
| --- | --- |
| `WorkingDirectory=<project>` | Files like `quotes.txt` are relative to the working directory. |
| `Environment=PATH=...` | Must include the directory of `deno` or `node` (for a per-user Deno install, `/home/<user>/.deno/bin`) and of `ffmpeg`. |
| `Restart=on-failure`, `RestartSec=5` | Brings the bot back after a crash and after `/reboot`, which exits with a non-zero status on purpose. |
| `StandardOutput/StandardError=append:<project>/output.log` | All logs go to `output.log`. |
| `NoNewPrivileges`, `PrivateTmp`, `ProtectSystem=full`, `ProtectHome=true`, empty `CapabilityBoundingSet`, `LockPersonality`, `RestrictSUIDSGID` | Sandboxing. |
| `ReadWritePaths=<project>` | Makes the project directory writable again under `ProtectHome`/`ProtectSystem`. Anything else the bot must write needs to be listed here too. |

Run the service as a dedicated unprivileged user that owns the project
directory, never as root.

## `/reboot` behaviour

`/reboot` saves the queue, asks for confirmation, disconnects and exits with a
non-zero status. Under systemd (`Restart=on-failure`) the bot comes back and
admins can run `/restorequeue`. Without a supervisor (foreground, `screen`,
`start.sh`) the bot simply stops.

## macOS

There is no bundled launchd plist. Run the bot in `screen` or with the
start/stop scripts, or write a launchd job that runs `venv/bin/python main.py`
with the project as working directory and a `PATH` that includes `ffmpeg` and
`deno`.
