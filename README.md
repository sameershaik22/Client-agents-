# Client Machine · one line → leads, website audit, pitches, follow-up plan

**Free from @kaamchor_ai.** Six AI agents that work as one crew inside Claude Code, built for
freelancers and small agencies who sell websites, booking pages or Google profile work.
You type one line (`"dentists Kondapur"`). A few minutes later you have a folder with:

| File | What it is | Agent |
|---|---|---|
| `leads.csv` | real local businesses: name, area, website (or `none`), public contact, what they do | **Khoji** (finder) |
| `audit.csv` / `audit.md` | each website checked: https, mobile, WhatsApp button, booking, Maps, reviews, footer year → score 0–10 | **Jaanch** (auditor) |
| `pitches.md` / `pitches.csv` | one personal pitch per lead: Hinglish WhatsApp (≤ 60 words) + English email (≤ 110 words) | **Dastak** (pitch writer) |
| `followups.md` / `followup_plan.csv` / `aaj_ka_plan.md` | day 3 / 7 / 14 follow-ups with dates, and who to message first today | **Peecha** (follow-up) |
| `bookings.csv` + a Google Calendar event with a Meet link | offers your free slots to a lead who said yes, books the one they pick | **Milan** (call booker, optional) |
| `report-<date>.md` + tags/notes in the Relay CRM | who replied, who said yes, calls booked, who is due tomorrow | **Hisaab** (CRM + nightly report, optional) |

Milan and Hisaab need two optional add-ons: **Relay** (WhatsApp Business API + CRM, connected as an MCP server) and a
small **Google Apps Script** in your own Google account for Meet links. Without them the first four agents work exactly as before.

See `samples/example-output/` for a real run (dentists in Kondapur, Hyderabad, 7 leads; names and numbers changed for privacy).
**New to Claude Code? Read `HOW_TO_USE.md` (or the PDF guide) first.**

**Prefer n8n?** The same crew is also an n8n workflow: `n8n/Client_Machine.json` + `n8n/N8N_SETUP.md` (form → Google Maps leads → website check → pitches → follow-up CSV). n8n version chahiye? `n8n/N8N_SETUP.md` padho.

Nothing is sent on its own. The agents only write drafts (and, with Relay, an `outbox.csv`). With Relay connected,
`/client` shows you the outbox and sends only the rows you say yes to, in that chat.

---

## Hinglish: 2 minute setup

1. **Claude Code install karo** (Mac / Windows / Linux): https://code.claude.com/docs/en/setup (Pro ya usse upar ka plan, ya API account chahiye).
2. **Python 3** hona chahiye (`python3 --version`). Windows: `winget install Python.Python.3.12`.
3. Ek naya folder banao (e.g. `clients`) aur is zip ka **`.claude`** aur **`samples`** folder usme copy karo. (Mac pe `.claude` hidden hota hai: Finder mein `Cmd + Shift + .`)
4. `samples/profile.txt` ko `profile.txt` naam se copy karo aur apni details bharo: naam, services + price, proof, booking link.
5. Terminal mein us folder mein jao aur `claude` chalao. "Do you trust this folder?" → **Yes**.
6. Type karo:
   ```
   /client "dentists Kondapur Hyderabad" profile.txt 7
   ```
   (niche + area, aapki profile file, kitne leads)
7. Output: `client/<date>-<niche>/` folder. Pehle `aaj_ka_plan.md` padho.

## English: 2 minute setup

1. Install Claude Code: https://code.claude.com/docs/en/setup (needs a Pro or higher plan, or an API account).
2. Have Python 3 (`python3 --version`).
3. Make a new folder and copy this zip's **`.claude`** and **`samples`** folders into it.
4. Copy `samples/profile.txt` to `profile.txt` and fill in your name, services, prices, proof and booking link.
5. Open a terminal in that folder, run `claude`, answer **Yes** to "trust this folder".
6. Run `/client "dentists Kondapur Hyderabad" profile.txt 7`.
7. Everything lands in `client/<date>-<niche>/`. Start with `aaj_ka_plan.md`.

---

## How the crew works

```
/client "<niche + area>" profile.txt <count>
   │
   ├─ Khoji   → leads.csv          (web search, skips directories and big chains)
   ├─ Jaanch  → audit.csv/.md      (python3 .claude/client/jaanch.py, reads each site's own HTML)
   ├─ Dastak  → pitches.md/.csv    (uses the real gap of each lead + your profile.txt)
   ├─ Peecha  → followups + aaj_ka_plan.md
   └─ Hisaab  → report-<date>.md         (only with Relay)

/client ... send      → Dastak also fills outbox.csv; you OK the batch; /client sends it via Relay
/client followup      → Peecha puts today's due follow-ups in the outbox
/client book <name>   → Milan offers slots, then books the pick in Google Calendar with a Meet link
/client report        → Hisaab tags leads in the CRM and writes tonight's report
```

See `HOW_TO_USE.md` section 7 for the Relay and Google Meet setup.

## Rules the crew follows

- Agents never send. Only `/client` sends, only with Relay connected, only the outbox rows you OK'd in that chat.
- Cold first messages use your approved WhatsApp template; max 20 sends a day from one number.
- It never logs in or fills forms on anyone's site.
- Only public business contacts. No personal numbers, no scraping behind logins.
- No fake claims: pitches use only the proof you wrote in `profile.txt`.
- Max 3 follow-ups; anyone who says no or "stop" gets nothing more.
- Follow WhatsApp's business rules and India's DPDP Act: message businesses one by one, by hand.

Cost: the agents are free. Claude Code itself needs your own plan or API credit (our test run of 7 leads cost about $1.2 in API terms).

**Apne business ke liye ye agents setup karwane hain? Free call book karo:**
https://calendar.google.com/calendar/appointments/schedules/AcZssZ2ZI6Dqh2h1_ZDYvYyeQvzmzxSRp9yCcr0mHPj0WDpbplw-pbnv-e_5B6NI8tjpjhDK8GYfs2ol
