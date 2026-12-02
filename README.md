# claude-slack-wait

A [Claude Code](https://code.claude.com) skill for one moment: Claude has sent a Slack message and needs the reply.

Instead of checking Slack over and over (every check costs tokens), Claude starts a small script in the
background and goes idle. When the reply arrives, the script exits, Claude wakes up with the answer and continues.

```
Claude: sends a Slack message that needs an answer
Claude: starts wait_reply.py in the background, then idles (0 tokens)
Reply:  arrives in the thread or the same conversation
Script: prints it and exits
Claude: wakes up with the answer and continues
```

How and when Claude sends Slack messages is up to you (a Slack MCP server, a connector, a script).
This skill only handles the waiting. To send as a specific Slack account instead of your connector, see
[claude-slack-send](https://github.com/chmod-777-shauli/claude-slack-send).

## Install

### 1. Get a Slack user token (about 2 minutes)

The script reads replies as the account the token belongs to, with read-only access to conversations that account is in.

**Use a token for the Slack account that sends the messages Claude waits on.** (Strictly, any account
that can read the conversation works: a member of the channel, or a participant in the DM. The sender
is the one account that always can.)

1. Signed in to Slack as that account, go to [api.slack.com/apps](https://api.slack.com/apps) > **Create New App** > **From a manifest**.
2. Pick your workspace, paste [`slack-app-manifest.yaml`](slack-app-manifest.yaml), and create the app.
3. **OAuth & Permissions** > **Install to Workspace** > **Allow**. (Some workspaces need admin approval.)
4. Copy the **User OAuth Token** (starts with `xoxp-`).

### 2. Install the skill

```bash
git clone https://github.com/chmod-777-shauli/claude-slack-wait.git ~/.claude/skills/slack-wait
bash ~/.claude/skills/slack-wait/install.sh
```

Paste the token when asked. It's saved to `~/.claude/slack-wait.token`, readable only by you.

### 3. Tell Claude to use it

Add this line to `~/.claude/CLAUDE.md` (all projects) or the project's `CLAUDE.md`:

```
When you send a Slack message that needs a reply, use the slack-wait skill to wait for it.
```

Then start a new Claude Code session.

## Test

```bash
python3 ~/.claude/skills/slack-wait/wait_reply.py "<link to any Slack message>"
```

Reply to that message. The script prints your reply and exits.

## Script options

```
wait_reply.py <message permalink>
wait_reply.py <channel_id> <message_ts>

  --from USER_ID     only accept a reply from this user
  --thread-only      only accept replies in the message's thread
  --poll 20          seconds between checks (default 20)
  --hours 24         give up after this long (exit code 2)
```

Keep your token private: it can read your Slack messages. Revoke it anytime from the app's OAuth & Permissions page.

## Update / uninstall

```bash
git -C ~/.claude/skills/slack-wait pull                              # update
rm -rf ~/.claude/skills/slack-wait ~/.claude/slack-wait.token        # uninstall
```

## License

MIT
