# Quotes and quote guesser

The bot can mirror a Discord "quotes" channel to a local file, post random
quotes, and run a daily "who said it?" game in the web UI.

## Quotes channel

Set `QUOTES_ID` to the channel ID (see [[Discord Application Setup]]). `0` or
unset disables the quotes channel.

| Command | Purpose |
| --- | --- |
| `/backup_teekkari_quotes` | Scan the quotes channel and back up all messages to `quotes.txt`. |
| `/random_quote` | Post a random saved quote. |

Behaviour:

- New messages in the channel are appended as they arrive; edits and deletions
  trigger a full re-backup.
- Reading the channel needs the Message Content intent.
- `quotes.txt` is written to the bot's **working directory**. Start the bot from
  the project directory (systemd's `WorkingDirectory=` does this).
- If you see `quotes.txt is empty. Run /backup_teekkari_quotes to seed it.`, run
  the backup once.

`quotes.txt` is in `.gitignore`; do not commit it.

## Quote guesser

A daily game in the [[Web UI]].

Requirements:

- `QUOTE_GUESSER_ENABLED=true`
- `WEBUI_ENABLED=true` and the web UI module loaded
- attributed lines in `quotes.txt`, i.e. lines ending in ` - Author`

How it works:

- Everyone gets the same quote each day, with four possible authors.
- Three tries, worth 9, 6 and 3 points.
- A leaderboard shows the totals.
- Scores and history are stored in `quote_guesser_data.json`.
- Admins get an unlimited practice mode (the `∞` button) that does not affect
  scores.
