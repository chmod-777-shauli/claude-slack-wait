#!/usr/bin/env python3
"""Block until someone replies in a Slack thread, then print the reply and exit.
Polling happens here, in plain Python, so waiting costs Claude no tokens.

  wait_reply.py <message permalink>
  wait_reply.py <channel_id> <message_ts>
  By default a reply counts whether it's in the thread or posted anywhere in the channel/DM after the message.
  options: --from USER_ID (only accept this person)  --thread-only (ignore messages outside the thread)
           --poll 20 (seconds)  --hours 24 (give up after)

Token: SLACK_WAIT_TOKEN env var, or the first line of ~/.claude/slack-wait.token
Exit: 0 reply printed, 2 timeout
"""
import argparse, json, os, pathlib, re, sys, time, urllib.parse, urllib.request

API = os.environ.get("SLACK_WAIT_API", "https://slack.com/api")

def token():
    t = os.environ.get("SLACK_WAIT_TOKEN")
    f = pathlib.Path("~/.claude/slack-wait.token").expanduser()
    if not t and f.exists():
        t = f.read_text().strip().splitlines()[0]
    if not t:
        sys.exit("No Slack token: set SLACK_WAIT_TOKEN or create ~/.claude/slack-wait.token")
    return t

def call(tok, method, **params):
    req = urllib.request.Request(f"{API}/{method}?{urllib.parse.urlencode(params)}",
                                 headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.loads(r.read())
    if not res.get("ok"):
        raise RuntimeError(f"{method}: {res.get('error')}")
    return res

def parse_target(args):
    if len(args) == 1:  # permalink: .../archives/C123/p1700000000123456[?thread_ts=...]
        m = re.search(r"/archives/([A-Z0-9]+)/p(\d{10})(\d{6})", args[0])
        if not m:
            sys.exit(f"Can't parse permalink: {args[0]}")
        ch, ts = m.group(1), f"{m.group(2)}.{m.group(3)}"
        q = urllib.parse.parse_qs(urllib.parse.urlparse(args[0]).query)
        return ch, q.get("thread_ts", [ts])[0], ts
    if len(args) == 2:
        return args[0], args[1], args[1]
    sys.exit("Usage: wait_reply.py <permalink> | <channel_id> <message_ts>")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", nargs="+")
    ap.add_argument("--from", dest="who")
    ap.add_argument("--thread-only", action="store_true")
    ap.add_argument("--dm", action="store_true", help=argparse.SUPPRESS)  # old flag, now the default
    ap.add_argument("--poll", type=int, default=20)
    ap.add_argument("--hours", type=float, default=24)
    a = ap.parse_args()
    ch, thread, after = parse_target(a.target)
    tok, deadline = token(), time.time() + a.hours * 3600
    print(f"Waiting for a reply to {ch}/{after}...", flush=True)
    while True:
        try:
            msgs = call(tok, "conversations.replies", channel=ch, ts=thread, oldest=after).get("messages", [])
            if not a.thread_only:
                msgs += call(tok, "conversations.history", channel=ch, oldest=after).get("messages", [])
        except Exception as e:  # network blips: keep waiting
            print(f"(poll error: {e})", file=sys.stderr, flush=True)
            msgs = []
        seen, replies = set(), []
        for m in msgs:
            if m["ts"] in seen or float(m["ts"]) <= float(after) or m.get("bot_id"):
                continue
            if a.who and m.get("user") != a.who:
                continue
            seen.add(m["ts"]); replies.append(m)
        if replies:
            print("REPLY:")
            for m in sorted(replies, key=lambda m: float(m["ts"])):
                print(f"{m.get('user')}: {m.get('text', '')}")
            return
        if time.time() > deadline:
            print(f"TIMEOUT after {a.hours:g}h. Run the same command again to keep waiting.")
            sys.exit(2)
        time.sleep(a.poll)

if __name__ == "__main__":
    main()
