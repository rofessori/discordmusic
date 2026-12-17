# discordmusic

**discordmusic** is a self-hosted Discord music bot for a single server. It plays
audio from YouTube in voice channels and adds a queue, saved playlists, per-user
favorites, an optional web UI, Spotify playlist import, an optional live-stream
module and a few quote utilities.

Everything runs on your own machine: one Python process, your own bot token and
local files for playlists and cache. No hosted service is involved.

## Features at a glance

| Area | What you get | Read more |
| --- | --- | --- |
| Playback | `/play` with YouTube links, YouTube playlist links or search text; queue, skip, pause, repeat, 0.1x–2x speed; a now-playing message with reaction controls. | [[Playback and Queue]] |
| Fair use | Voice votes for skip/stop/volume, a 50 % volume safety cap, per-user restriction groups and a queue limit for non-admins. | [[Playback and Queue]] |
| Playlists and favorites | Saved playlists with owners, managers, public/private visibility, locking and soft delete with rescue; per-user favorites via the ⭐ reaction. | [[Playlists]] |
| Download or stream | Audio is cached locally for stable playback (with size caps and cleanup), or streamed directly in stream-only mode. | [[Playback and Queue]] |
| Web UI | Personal, short-lived links from `/webui` to manage playlists, the queue and favorites; admin status and logs. | [[Web UI]] |
| Spotify import | `/spotify import` matches a public Spotify playlist to YouTube with a confidence score and interactive review. | [[Spotify Import]] |
| Live streams | Admins can play HLS, RTMP, HTTP or YouTube live streams into voice, with automatic reconnects and an optional URL-refresh webhook. | [[Live TV and Streams]] |
| Quotes | Back up a quotes channel, post random quotes, and a daily "who said it?" game in the web UI. | [[Quotes and Quote Guesser]] |
| Operator tools | Setup wizard, updater and health check, startup diagnostics, `/status`, `/config show`, audit logs. | [[Setup Wizard]], [[Updating]] |

## Quick start

```bash
git clone https://github.com/rofessori/discordmusic.git
cd discordmusic
python3 setup_assistant.py
```

The setup wizard asks for your bot token and IDs, writes `.env`, creates the
virtual environment, installs dependencies and can start the bot. Then run
`/help` in your server.

New here? Follow these in order:

1. [[Installation]]: requirements and system packages
2. [[Discord Application Setup]]: create the bot and invite it
3. [[Setup Wizard]]: write the configuration
4. [[Running as a Service]]: keep it running
5. [[Security Hardening]]: review before exposing anything

## Quick links

- [[Commands]]: every slash command by category
- [[Configuration]]: full environment variable reference
- [[Troubleshooting]] and [[FAQ]]
- [[Architecture]] and [[Contributing]] for developers
- [[Changelog]]

## License and credit

Licensed under [CC BY-NC-SA 4.0](https://github.com/rofessori/discordmusic/blob/main/LICENSE).
Original code by **alwayslati**, maintained and extended by rofessori.
