---
name: slack-wait
description: Wait for a reply to a Slack message without spending tokens. Use whenever you have sent a Slack message (question, approval request, DM) and need the answer before continuing.
---

# slack-wait

After you send a Slack message that needs an answer, don't check Slack repeatedly. Let a script wait.

1. Send the message as usual (Slack tool or any other way) and keep its permalink,
   or its channel ID and message `ts`.
2. Start the waiter with the Bash tool and `run_in_background: true`:
   ```bash
   python3 ~/.claude/skills/slack-wait/wait_reply.py "<permalink>"
   # or: python3 ~/.claude/skills/slack-wait/wait_reply.py <channel_id> <ts>
   ```
   A reply counts whether it's in the thread or posted anywhere in that channel or DM afterwards.
   For a DM to someone else, add `--from <their user ID>` so only their answer counts.
   If several questions are open in the same channel at once, add `--thread-only` to each so answers don't mix.
3. Continue any work that doesn't need the answer. If none is left, end your turn with a one-line status.
   Do not poll the output, sleep, or re-check Slack. You are notified when the script exits.
4. When it exits:
   - `REPLY:` act on the answer and continue.
   - `TIMEOUT` (exit 2): run the same command again in the background, or send a reminder first.
5. If the user answers in the chat before Slack, use that answer and stop the background waiter.
   Optionally reply in the Slack thread that it was answered in the app.

While a waiter is running, don't post in that channel or DM as the user's account (unless the waiter uses
`--from` with someone else's ID), or it will take your own message as the reply.
