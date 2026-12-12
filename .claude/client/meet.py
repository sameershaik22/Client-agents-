#!/usr/bin/env python3
"""Client Crew · talk to your Meet Booker (meet_booker.gs) from Claude Code.

  python3 .claude/client/meet.py free [--days 3] [--max 6]
  python3 .claude/client/meet.py book --start 2026-12-16T05:30:00.000Z --title "Smile Dental x Pixel Studio · 15 min" [--minutes 30] [--note "..."] [--guest-email a@b.com --send-invite]
  python3 .claude/client/meet.py link --start 2026-12-16T05:30:00.000Z --title "..." [--minutes 30] [--note "..."]

Reads MEET_BOOKER_URL and MEET_BOOKER_SECRET from the environment or from .env. Prints JSON. Never prints the secret.
"""
import argparse, json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone


def env(name):
    if os.environ.get(name):
        return os.environ[name]
    for path in ('.env', os.path.join(os.path.dirname(__file__), '..', '..', '.env')):
        try:
            for line in open(path, encoding='utf-8'):
                k, _, v = line.strip().partition('=')
                if k.strip() == name:
                    return v.strip().strip('"').strip("'")
        except FileNotFoundError:
            pass
    return ''


def call(body):
    url, secret = env('MEET_BOOKER_URL'), env('MEET_BOOKER_SECRET')
    if not url or not secret:
        return {'error': 'not_set_up', 'hint': 'Set MEET_BOOKER_URL and MEET_BOOKER_SECRET in .env (see HOW_TO_USE.md), or use the "link" command.'}
    req = urllib.request.Request(url, data=json.dumps({**body, 'secret': secret}).encode(), headers={'Content-Type': 'application/json'})
    try:  # Apps Script answers with a redirect; urllib follows it as a GET, which is what Google expects
        with urllib.request.urlopen(req, timeout=60) as r:
            text = r.read().decode('utf-8', 'replace')
    except Exception as e:  # noqa: BLE001
        return {'error': 'cannot_reach_meet_booker', 'detail': type(e).__name__}
    try:
        return json.loads(text)
    except ValueError:
        return {'error': 'not_json', 'hint': 'Check the web app is deployed with access "Anyone" and the URL ends in /exec.'}


def gcal_link(start, minutes, title, note):
    s = datetime.fromisoformat(start.replace('Z', '+00:00')).astimezone(timezone.utc)
    e = s + timedelta(minutes=minutes)
    f = lambda d: d.strftime('%Y%m%dT%H%M%SZ')
    q = urllib.parse.urlencode({'action': 'TEMPLATE', 'text': title, 'dates': f'{f(s)}/{f(e)}', 'details': note or ''})
    return 'https://calendar.google.com/calendar/render?' + q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['free', 'book', 'link'])
    ap.add_argument('--days', type=int, default=3)
    ap.add_argument('--max', type=int, default=6)
    ap.add_argument('--start')
    ap.add_argument('--minutes', type=int, default=30)
    ap.add_argument('--title')
    ap.add_argument('--note', default='')
    ap.add_argument('--guest-email')
    ap.add_argument('--send-invite', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'free':
        res = call({'action': 'free', 'days': a.days, 'max': a.max})
    else:
        if not a.start or not a.title:
            ap.error('--start and --title are needed')
        if a.cmd == 'link':
            res = {'calendar_link': gcal_link(a.start, a.minutes, a.title, a.note),
                   'next': 'Open it, tick "Add Google Meet video conferencing", save, then copy the Meet link.'}
        else:
            body = {'action': 'book', 'start': a.start, 'minutes': a.minutes, 'title': a.title, 'description': a.note}
            if a.guest_email:
                body.update(guest_email=a.guest_email, send_invite=a.send_invite)
            res = call(body)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(1 if 'error' in res else 0)


if __name__ == '__main__':
    main()
