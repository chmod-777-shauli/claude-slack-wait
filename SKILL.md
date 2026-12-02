---
name: slack-wait
description: Use right after sending a Slack message that needs a reply before you can continue. Waits for the reply with a background script instead of checking Slack repeatedly, so waiting costs no tokens.
---

# slack-wait

After sending a Slack message you need an answer to:

1. Start the waiter with the Bash tool and `run_in_background: true`:
   ```bash
   python3 ~/.claude/skills/slack-wait/wait_reply.py "<message link>"
   # or: python3 ~/.claude/skills/slack-wait/wait_reply.py <channel_id> <message_ts>
   ```
   Add `--from <user ID>` if only one specific person's reply counts.
2. Don't check Slack, poll the output, or sleep. Continue other work, or end your turn.
   You are notified when the script exits.
3. When it exits:
   - `REPLY:` continue with the answer.
   - `TIMEOUT`: run the same command again in the background.
4. If the answer reaches you another way first (for example in the chat), use it and stop the script.

A reply counts whether it's in the message's thread or anywhere in that conversation after your message.
While waiting, don't post in that conversation as the same Slack account, or your own message will count as the reply.
