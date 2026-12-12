/**
 * Client Crew · Meet Booker (Google Apps Script web app, runs in YOUR Google account)
 *
 * What it does for the Milan agent:
 *   action "free" → your free 30-min slots in the next few days (from your Google Calendar)
 *   action "book" → creates a Calendar event WITH a Google Meet link and returns the link
 *
 * Setup (5 min, no Google Cloud project needed):
 *   1. script.google.com → New project → paste this file.
 *   2. Change SECRET below to a long random word. Keep it private.
 *   3. Left side "Services" (+) → add "Google Calendar API" (identifier: Calendar).
 *   4. Deploy → New deployment → type "Web app" → Execute as: Me → Who has access: Anyone → Deploy.
 *      Google asks you to allow Calendar access once: allow it (it is your own script).
 *   5. Copy the Web app URL. Put it in .env as MEET_BOOKER_URL and the secret as MEET_BOOKER_SECRET.
 * Nobody can use the URL without the secret. Guests get NO email invite unless you pass send_invite: true.
 */
const SECRET = 'change-me-to-a-long-random-word';
const TZ = 'Asia/Kolkata', UTC_OFFSET = '+05:30'; // change both together if you are not in India
const DAY_START = 10, DAY_END = 19; // working hours, 24h clock
const SLOT_MIN = 30;

function doPost(e) {
  let b;
  try { b = JSON.parse(e.postData.contents); } catch (err) { return out({ error: 'bad_json' }); }
  if (!b || b.secret !== SECRET || SECRET.indexOf('change-me') === 0) return out({ error: 'bad_secret' });
  try {
    if (b.action === 'free') return out(free(b));
    if (b.action === 'book') return out(book(b));
    return out({ error: 'unknown_action', actions: ['free', 'book'] });
  } catch (err) {
    return out({ error: String(err && err.message || err) });
  }
}

/** b: { days?: 3, max?: 6 } → { tz, slots: [{start, end, label}] } */
function free(b) {
  const days = Math.min(Number(b.days || 3), 7), max = Math.min(Number(b.max || 6), 20);
  const cal = CalendarApp.getDefaultCalendar();
  const now = new Date(), slots = [];
  for (let d = 0; d < days + 3 && slots.length < max; d++) {
    const day = new Date(now.getTime() + d * 86400000);
    const ymd = Utilities.formatDate(day, TZ, 'yyyy-MM-dd');
    const dow = Utilities.formatDate(day, TZ, 'u'); // 1=Mon … 7=Sun
    if (dow === '7') continue;
    const from = parseLocal(ymd, DAY_START), to = parseLocal(ymd, DAY_END);
    const busy = cal.getEvents(from, to).filter((ev) => !ev.isAllDayEvent())
      .map((ev) => [ev.getStartTime().getTime(), ev.getEndTime().getTime()]);
    for (let t = from.getTime(); t + SLOT_MIN * 60000 <= to.getTime() && slots.length < max; t += SLOT_MIN * 60000) {
      const s = t, e = t + SLOT_MIN * 60000;
      if (s < now.getTime() + 2 * 3600000) continue; // at least 2 h from now
      if (busy.some(([bs, be]) => s < be && e > bs)) continue;
      slots.push({ start: new Date(s).toISOString(), end: new Date(e).toISOString(),
        label: Utilities.formatDate(new Date(s), TZ, 'EEE d MMM, h:mm a') });
      t += SLOT_MIN * 60000; // leave a gap so offered slots are spread out
    }
  }
  return { tz: TZ, slots: slots };
}

/** b: { start (ISO), minutes?: 30, title, description?, guest_email?, send_invite?: false } → { event_id, meet_link, start, label } */
function book(b) {
  if (!b.start || !b.title) throw new Error('need start and title');
  const start = new Date(b.start), end = new Date(start.getTime() + Number(b.minutes || SLOT_MIN) * 60000);
  const clash = CalendarApp.getDefaultCalendar().getEvents(start, end).filter((ev) => !ev.isAllDayEvent());
  if (clash.length) throw new Error('slot_taken');
  const ev = {
    summary: String(b.title).slice(0, 120),
    description: String(b.description || '').slice(0, 2000),
    start: { dateTime: start.toISOString(), timeZone: TZ },
    end: { dateTime: end.toISOString(), timeZone: TZ },
    conferenceData: { createRequest: { requestId: Utilities.getUuid(), conferenceSolutionKey: { type: 'hangoutsMeet' } } },
  };
  if (b.guest_email) ev.attendees = [{ email: String(b.guest_email) }];
  const made = Calendar.Events.insert(ev, 'primary', { conferenceDataVersion: 1, sendUpdates: b.send_invite ? 'all' : 'none' });
  const link = made.hangoutLink || ((made.conferenceData || {}).entryPoints || []).filter((p) => p.entryPointType === 'video').map((p) => p.uri)[0];
  return { event_id: made.id, meet_link: link || null, start: made.start.dateTime,
    label: Utilities.formatDate(start, TZ, 'EEE d MMM, h:mm a'), calendar_link: made.htmlLink };
}

function parseLocal(ymd, hour) {
  return new Date(ymd + 'T' + String(hour).padStart(2, '0') + ':00:00' + UTC_OFFSET);
}
function out(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
