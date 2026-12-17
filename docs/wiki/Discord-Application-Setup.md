# Discord application setup

The bot needs its own Discord application and bot user. This takes a few
minutes in the Discord Developer Portal.

## 1. Create the application

1. Open the [Discord Developer Portal](https://discord.com/developers/applications)
   and click **New Application**.
2. Give it a name. This is the name members will see.

## 2. Bot token and intents

Go to **Bot**:

- Click **Reset Token** and copy the token. This is your `BOT_TOKEN`. Anyone
  with the token controls the bot, so never share or commit it.
- Under **Privileged Gateway Intents**, enable **Message Content Intent**. The
  bot requests it for the guided playlist flow (which reads your replies) and
  for the quote backup. Without it, login fails with
  `PrivilegedIntentsRequired`.
- The **Server Members** and **Presence** intents are not needed.

## 3. Invite the bot

Go to **OAuth2 → URL Generator**:

- **Scopes:** `bot` and `applications.commands`.
- **Bot permissions:** View Channels, Send Messages, Embed Links, Attach Files,
  Read Message History, Use External Emojis, Add Reactions, Connect, Speak.
- Optional: **Manage Messages**, so the bot can remove other users' reactions
  from its control messages.

Open the generated URL and add the bot to your server.

## 4. Copy the IDs

In Discord, enable **Developer Mode** (User Settings → Advanced). Then:

| Value | How to copy it | Variable |
| --- | --- | --- |
| Server ID | Right-click the server icon → **Copy Server ID** | `MY_GUILD` |
| Your user ID | Right-click your name → **Copy User ID** | `ADMIN_USER_ID` |
| Admin role ID (optional) | Server Settings → Roles → right-click a role → **Copy Role ID** | `ADMIN_ROLE_ID` |
| Quotes channel ID (optional) | Right-click a channel → **Copy Channel ID** | `QUOTES_ID` |

All IDs must be numeric. A value with extra characters stops the bot with
`<NAME> must be a numeric Discord snowflake.`

## Notes

- Slash commands are synced only to the guild in `MY_GUILD` when the bot starts.
  They do not appear in other servers or in DMs.
- Admin rights come from `ADMIN_USER_ID` and `ADMIN_ROLE_ID`. Role *names* only
  count when `ALLOW_ADMIN_ROLE_NAME=true`, which is not recommended. See
  [Security Hardening: admin access](Security-Hardening#admin-access).
- If the token ever leaks, reset it in the Developer Portal immediately.

Next: [[Setup Wizard]].
