# Contributing

Bug reports, fixes and documentation improvements are welcome.

## Reporting bugs

[Open an issue](https://github.com/rofessori/discordmusic/issues) with:

- the commit you run (`git rev-parse --short HEAD`),
- OS and Python version,
- what you did, what you expected, what happened,
- relevant log lines from `output.log`.

Remove bot tokens, cookies, secrets, server IDs and user IDs from anything you
post.

## Reporting security issues

**Do not open a public issue with vulnerability details.** Use GitHub's private
vulnerability reporting for the repository. If that is not available, open an
issue titled `security report - private contact needed` without any details and
wait for a private channel. The full process, what to include and what counts as
security-sensitive are in the
[security policy](https://github.com/rofessori/discordmusic/blob/main/SECURITY.md).

If you think a bot token was exposed, rotate it in the Discord Developer Portal
immediately; do not wait for a fix.

## Development setup

```bash
git clone https://github.com/rofessori/discordmusic.git
cd discordmusic
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Use a separate test bot and a test server for development (`.env` with its own
`BOT_TOKEN` and `MY_GUILD`). See [[Installation]] and [[Configuration]].

## Branches and pull requests

- `main` is the default branch.
- Create a branch from `main` named after the change, for example
  `fix/webui-port-fallback` or `feature/playlist-export`.
- Keep a pull request focused on one change; separate refactors from behaviour
  changes.
- Open the pull request against `main`. CodeQL analysis runs on pushes and pull
  requests to `main`.
- Describe what changed and how you tested it (commands run in a test server,
  log output).

## Code style and lint

The project uses [ruff](https://docs.astral.sh/ruff/) for linting with its
default rule set (there is no project-specific ruff configuration):

```bash
pip install ruff
ruff check .
```

Run it before opening a pull request and do not introduce new warnings in the
files you touch. Avoid mass reformatting of untouched code, since `main.py` is
large and wide diffs are hard to review.

## Where to make changes

- Optional module code lives in `modules/`. The root copies
  (`spotify_import.py`, `tv_stream.py`, `quote_guesser.py`) are legacy fallbacks;
  see [[Architecture]] before relying on them.
- `update.py` and `modules/update.py` should stay identical.
- `setup_assistant.py` and `update.py` must remain standard-library only, since
  they run before the venv exists. Run `python3 setup_assistant.py --self-test`
  after changing the wizard.
- Never write a secret into a file without mode `0600`.

## Documentation and changelog

- Update the relevant file in `docs/` (and this wiki, if it applies) when you
  change behaviour, commands or configuration.
- Add a dated entry to `bugsplat-changelog.md` for fixes and changes.
- Update `RECENT_UPDATES.md` for user-facing changes that should appear in
  `/whatsnew`. Keep it short enough for a Discord message.

## License

By contributing you agree that your contribution is licensed under the
project's [CC BY-NC-SA 4.0](https://github.com/rofessori/discordmusic/blob/main/LICENSE)
license.
