# claude-slack-wait

A [Claude Code](https://code.claude.com) skill that lets Claude wait for your Slack reply **without spending tokens**.

Let Claude work on its own and ping you on Slack when it needs you. Without this skill, Claude would
have to keep checking Slack while it waits, and every check costs tokens. With it, a small script does
the waiting and Claude sits idle. When you reply, the script exits, Claude wakes up, reads your answer
and keeps going.

```
Claude: sends you a question on Slack
Claude: starts wait_reply.py in the background, then idles (0 tokens)
You:    reply in Slack, whenever
Script: sees the reply, prints it, exits
Claude: wakes up with your answer and continues
```

## Features

- Waits for a reply in the message's thread **or** anywhere in that channel / DM after the message.
- `--from <user ID>` to only accept a reply from a specific person (e.g. a reviewer you DM'd).
- `--thread-only` when several questions are open in the same channel.
- If you answer in the Claude Code chat instead, Claude uses that answer and stops the waiter.
- Python 3 standard library only. No dependencies, no server, no bot.

## Install

### 1. Create a Slack app and get your user token (about 2 minutes)

The token lets the script read replies **as you**. It only gets read access to conversations you're already in.

1. Go to [api.slack.com/apps](https://api.slack.com/apps) > **Create New App** > **From a manifest**.
2. Pick your workspace and paste the contents of [`slack-app-manifest.yaml`](slack-app-manifest.yaml). Create it.
3. Open **OAuth & Permissions** > **Install to Workspace** > **Allow**.
   (Some workspaces need an admin to approve this first.)
4. Copy the **User OAuth Token**. It starts with `xoxp-`.

You don't need the client secret, signing secret or verification token.

### 2. Install the skill

```bash
git clone https://github.com/chmod-777-shauli/claude-slack-wait.git ~/.claude/skills/slack-wait
bash ~/.claude/skills/slack-wait/install.sh
```

To update later: `git -C ~/.claude/skills/slack-wait pull`

Paste your token when asked. It's saved to `~/.claude/slack-wait.token`, readable only by you.
Then start a new Claude Code session.

### 3. Test it

```bash
python3 ~/.claude/skills/slack-wait/wait_reply.py "<link to any Slack message>"
```

Reply to that message in Slack. The script should print your reply and exit.

## Usage

Nothing special. Whenever Claude sends a Slack message and needs an answer, it uses the skill.
You can also ask for it directly: *"Ask me on Slack in #my-project and wait for my answer."*

How Claude sends the message is up to you: a Slack MCP server or connector, a script, anything that
gives back a message link or channel ID and timestamp.

The script on its own:

```bash
wait_reply.py <message permalink>
wait_reply.py <channel_id> <message_ts>

  --from USER_ID     only accept a reply from this user
  --thread-only      only accept replies in the message's thread
  --poll 20          seconds between checks (default 20)
  --hours 24         give up after this long (exit code 2)
```

Exit codes: `0` reply printed, `2` timed out.

## Good to know

- **Use a dedicated channel or a DM.** By default any new message in the channel after the question
  counts as the answer. In a busy channel, use `--thread-only`.
- **Same account caveat.** If Claude posts as you, it must not post in that channel while waiting,
  or the waiter will take its own message as your answer. The skill tells Claude this.
- **Notifications.** Slack doesn't notify you about messages you send yourself. If Claude posts as you,
  you'll only see questions when you look. Post from a second account, or @mention one, to get pinged.
- **Keep your token private.** It can read your Slack messages. Revoke it anytime from the app's
  OAuth & Permissions page.
- **Sharing in a team.** Each person needs their own token. Add teammates as collaborators on your app,
  and they each click Install to get theirs, or they create their own app from the manifest.

## Uninstall

```bash
rm -rf ~/.claude/skills/slack-wait ~/.claude/slack-wait.token
```

Then remove the app from your Slack workspace.

## License

MIT
