#!/usr/bin/env python3
"""Turn Slack message references into a date and a permalink.

Reads one reference per line on stdin:
    <channel_id> <ts> [<parent_ts>]
and prints one line per reference:
    <YYYY-MM-DD> <permalink>

<ts> is the message timestamp shown in Slack MCP results, for example
1779226545.177669. Give <parent_ts> when the message is a reply in a thread
(the value after "thread:" in get_thread results), so the link opens the
thread. Dates are in UTC.

The workspace URL defaults to Red Hat's; set SLACK_WORKSPACE_URL to change it.
"""
import datetime
import os
import sys

WORKSPACE = os.environ.get("SLACK_WORKSPACE_URL", "https://redhat-internal.slack.com").rstrip("/")


def ref(channel, ts, parent=None):
    date = datetime.datetime.fromtimestamp(float(ts), datetime.timezone.utc).strftime("%Y-%m-%d")
    url = f"{WORKSPACE}/archives/{channel}/p{ts.replace('.', '')}"
    if parent and parent != ts:
        url += f"?thread_ts={parent}&cid={channel}"
    return f"{date} {url}"


def main():
    status = 0
    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        if len(parts) not in (2, 3):
            print(f"error: expected '<channel_id> <ts> [<parent_ts>]', got: {line.strip()}", file=sys.stderr)
            status = 1
            continue
        try:
            print(ref(*parts))
        except ValueError:
            print(f"error: not a Slack timestamp: {line.strip()}", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
