# Client Machine · How to use (Hinglish + English)

**Ek line likho, jaise "dentists in Kondapur, Hyderabad" → asli local businesses ki list, har website ki jaanch (kya kami hai, proof ke saath), har business ke liye alag Hinglish pitch, 3 follow-ups ki dates aur aaj ka plan.** 6 AI agents ek crew ki tarah kaam karte hain (Khoji, Jaanch, Dastak, Peecha, plus Milan jo Google Meet call book karta hai aur Hisaab jo CRM update karke report likhta hai; Milan aur Hisaab ka setup optional hai), aapke computer pe, Claude Code ke andar. Kuch bhi kisi ko send nahi hota: sab drafts aapke folder mein, aap khud ek-ek karke bhejte ho.

---

# Hinglish

## 1. Kya chahiye

- **Computer:** Mac (macOS 13 ya naya), Windows 10 (1809+) / Windows 11, ya Linux (Ubuntu 20.04+, Debian 10+). Kam se kam 4 GB RAM aur internet.
- **Claude account:** Pro, Max, Ultra, Team ya Enterprise plan, ya Console (API) account. **Free claude.ai plan mein Claude Code nahi chalta.**
- **Python 3** (free) — website check ek chhoti script karti hai. Mac/Linux pe aksar pehle se hota hai (`python3 --version`). Windows: `winget install Python.Python.3.12` ya python.org.
- **Aapki details** ek text file mein (naam, services + price, kaam ka proof, booking link). Sample: `samples/profile.txt`.
- Requirements badalti rehti hain. Latest yahan check karo: https://code.claude.com/docs/en/setup

## 2. Claude Code install karo

Terminal kholo (Mac: Spotlight mein "Terminal"; Windows: Start → "PowerShell") aur apne system ka command paste karo. Yeh commands official docs se copy kiye gaye hain:

**Mac / Linux / WSL:**
```bash
curl -fsSL https://claude.ai/install.sh | bash
```

**Windows PowerShell:**
```powershell
irm https://claude.ai/install.ps1 | iex
```

**Windows CMD:**
```batch
curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd
```

Install ke baad **naya terminal** kholo aur check karo:
```bash
claude --version
```
Version number aaya = install ho gaya. Pehli baar `claude` chalaoge to browser khulega, apne Claude account se **sign in** karo.

## 3. Pack set karo

1. Zip unzip karo. Andar ek `.claude` folder, `samples` folder aur yeh guide hai. (Mac pe dot wale folders hidden hote hain: Finder mein **Cmd + Shift + .** dabao.)
2. Ek naya folder banao, jaise `clients`, aur `.claude` + `samples` usme copy karo.
3. `samples/profile.txt` ko copy karke folder mein `profile.txt` naam se rakho aur **apni details** bharo: naam, studio, city, services + price, proof line, booking link (Calendly / Cal.com / Google Calendar).
4. Us folder mein terminal kholo:
   - Mac: Finder mein folder pe right-click → **New Terminal at Folder** (ya terminal mein `cd ~/clients`)
   - Windows: folder kholo, address bar mein `powershell` likho, Enter.
5. Type karo: `claude`
6. "Do you trust the files in this folder?" aayega → **Yes**. (Isi se 6 agents aur permissions load hote hain.)
7. Check: `/agents` type karo. khoji, jaanch, dastak, peecha dikhne chahiye.

## 4. Chalao

Pehle sample pe try karo:
```
/client "dentists in Kondapur, Hyderabad" samples/profile.txt
```
Apni niche aur area ke saath:
```
/client "cafes in Banjara Hills, Hyderabad" profile.txt 12
```
End wala number = kitne leads (default 8, max 20). Date bhi de sakte ho: `... profile.txt 8 2026-11-10`.

**Crew is order mein kaam karta hai:**

| # | Agent | Kya karta hai | File |
|---|---|---|---|
| 1 | **Khoji** | Web search se aapke area ke asli independent businesses (Justdial/Practo jaise directories nahi), unki website aur contact page | `leads.csv` |
| 2 | **Jaanch** | Har website kholta hai: chalti hai ya nahi, https, phone pe theek, WhatsApp button, online booking, Google Maps, reviews, search description, purana footer, enquiry form. Har business ka score 0-10 | `audit.csv`, `audit.md` |
| 3 | **Dastak** | Har business ko alag pitch: Hinglish WhatsApp (60 words tak) + English email, uski asli kami aur aapki matching service + price ke saath | `pitches.md`, `pitches.csv` |
| 4 | **Peecha** | Har lead ke 3 follow-ups (din 3, 7, 14), dates ke saath calendar, aur aaj kisko pehle message karna hai | `followups.md`, `followup_plan.csv`, `aaj_ka_plan.md` |

**Output kahan milega:** usi folder mein `client/<date>-<niche>/`, jaise `client/2026-11-08-dentists-kondapur/aaj_ka_plan.md`. Pehle `aaj_ka_plan.md` padho, phir `pitches.md` se message copy karke khud bhejo.

**Zaroori:** messages ek-ek karke, apne number/email se bhejo. Bulk/automated WhatsApp mat bhejo (number ban ho sakta hai). Koi "nahi" bole ya mana kare to us lead ko aage message mat karo — Peecha ka stop rule yahi kehta hai.

## 5. Apne hisaab se badlo

Har agent ek simple text file hai: `.claude/agents/` folder mein. Kisi bhi text editor (Notepad, TextEdit, VS Code) mein kholo, rules badlo, save karo. Agli `/client` se naye rules lagenge.

- Kaun se businesses chahiye / kaun se nahi: `khoji.md` mein "Skip" wali line badlo.
- Pitch ki bhasha ya length: `dastak.md` mein "Hinglish, ≤ 60 words" badlo.
- Follow-up ke din: `peecha.md` mein Day 3 / 7 / 14 badlo.
- Website ki kaun si kami zyada important: `.claude/client/jaanch.py` mein `WEIGHT` wali line (bada number = zyada score).
- Frontmatter (upar `---` ke beech wali lines) mat chhedo, sirf neeche ke rules badlo.

## 6. FAQ: common problems

| Problem | Hal |
|---|---|
| `claude: command not found` | Install ke baad naya terminal kholo. Phir bhi nahi? https://code.claude.com/docs/en/troubleshoot-install |
| `/client` command nahi dikhta | `.claude` folder galat jagah hai. Usi folder mein `claude` chalao jisme `.claude` hai. |
| Har step pe permission poochta hai | Folder trust nahi kiya. `claude` band karo, dobara kholo, trust pe **Yes**. Web search ke liye "Allow" dabao. |
| `python3: command not found` (Windows) | Python install karo (`winget install Python.Python.3.12`), naya terminal kholo. Claude `python` chalane ki permission maange to Allow karo. |
| Leads kam mile | Area bada karo ("Kondapur" → "Gachibowli, Hyderabad") ya niche badlo ("dentists" → "dental clinics"). |
| Kisi site pe "khul nahi rahi" aaya par browser mein khulti hai | Kuch sites bots ko block karti hain. Ek baar khud check karo; aisi lead ke pitch mein woh kami mat likho. |

Crew kuch bhi send nahi karta, sirf files likhta hai. Data aapke laptop pe rehta hai.

---

## 7. WhatsApp (Relay) + Google Meet: optional

Ye part optional hai. Iske bina pehle 4 agents waise hi chalte hain.

**Relay (WhatsApp Business API + CRM)**
1. Relay pe account banao, ek project aur ek API key (`rk_...`) lo. Pehle **sandbox number** use karo: real customer tak kuch nahi jaata.
2. Key ko file mein mat likho. Terminal mein `claude` chalane se pehle:
   ```
   export RELAY_API_KEY=rk_xxxxxxxx
   claude
   ```
   (Apna khud ka Relay server ho to `export RELAY_BASE_URL=https://aapka-server` bhi.) Pack ki `.mcp.json` isse `relay` MCP jodti hai. `claude` mein `/mcp` likho: `relay` connected dikhna chahiye.
3. Real number ke liye Meta mein 2 templates banao aur approve hone do: `client_intro` (body mein `{{1}}` business ka naam, `{{2}}` uski kami) aur `client_followup`. Naam `profile.txt` mein likho:
   ```
   relay_number: <phone_number_id>
   relay_intro_template: client_intro
   relay_followup_template: client_followup
   ```
   Sandbox mein `hello_world` (en_US) template chalta hai.
4. Chalao: `/client "dentists Kondapur" profile.txt 7 send`. Dastak `outbox.csv` banata hai. `/client` aapko table dikhata hai aur poochta hai "Send these 7?". Aap `yes`, `only 1,3` ya `no` bolo. Sirf jo aapne OK kiya wahi jaata hai.
5. Baad mein: `/client followup` (aaj ke follow-ups outbox mein), `/client report` (Hisaab CRM mein tag lagata hai aur `report-<date>.md` likhta hai).

**Google Meet booking (Milan)**
1. https://script.google.com → New project. `.claude/client/meet_booker.gs` ka poora text paste karo.
2. Upar `SECRET` badlo (koi lamba random text). Time zone aur working hours bhi wahi badal sakte ho.
3. Left side **Services +** → **Google Calendar API** add karo.
4. **Deploy → New deployment → Web app**: Execute as **Me**, Who has access **Anyone**. Pehli baar Google permission maangega: apne account se allow karo. Web app URL copy karo.
5. Pack folder mein `.env.example` ko `.env` naam se copy karo, `MEET_BOOKER_URL` aur `MEET_BOOKER_SECRET` bharo. `.env` kisi ko mat bhejo.
6. Check: `python3 .claude/client/meet.py free` aapke khaali slots dikhata hai.
7. Lead ne "haan" bola? `/client book "<business ka naam>"`. Milan 3 slots offer karta hai (outbox → aapka OK → send). Lead number reply kare, phir dobara `/client book "<naam>"`: Milan Calendar mein Meet link ke saath event banata hai, link wala message outbox mein, aur CRM mein lead `booked`.
   Setup nahi kiya? Milan ek Google Calendar link deta hai: kholo, "Add Google Meet" tick karo, save karo.

**Rules:** har batch pe aapka OK, ek number se din mein 20 se zyada nahi, pehla message hamesha approved template, aur jo "nahi"/"stop" bole use kuch nahi.

# English

## 1. What you need

- **Computer:** macOS 13+, Windows 10 (1809+) / 11, or Linux (Ubuntu 20.04+, Debian 10+). 4 GB+ RAM and internet.
- **Claude account:** Pro, Max, Ultra, Team, Enterprise or a Console (API) account. **The free claude.ai plan does not include Claude Code.**
- **Python 3** (free) for the website checker. Usually already on Mac/Linux; Windows: `winget install Python.Python.3.12`.
- Your details in a text file (name, services + prices, proof, booking link). Sample: `samples/profile.txt`.
- Current requirements: https://code.claude.com/docs/en/setup

## 2. Install Claude Code

Open a terminal and paste the command for your system (copied from the official docs):

- macOS / Linux / WSL: `curl -fsSL https://claude.ai/install.sh | bash`
- Windows PowerShell: `irm https://claude.ai/install.ps1 | iex`
- Windows CMD: `curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd`

Open a new terminal and run `claude --version`. Then run `claude` once and sign in in the browser.

## 3. Set up the pack

1. Unzip. Copy the `.claude` and `samples` folders into a new folder such as `clients` (on a Mac press Cmd + Shift + . to see hidden folders).
2. Copy `samples/profile.txt` to `profile.txt` and fill in your name, studio, city, services with prices, a proof line and your booking link.
3. Open a terminal in that folder, run `claude`, answer **Yes** to "Do you trust the files in this folder?". Type `/agents` to see the 6 agents.

## 4. Run it

```
/client "dentists in Kondapur, Hyderabad" samples/profile.txt     # try the sample first
/client "cafes in Banjara Hills, Hyderabad" profile.txt 12         # your niche, 12 leads
```

1. **Khoji** writes `leads.csv`: real independent businesses from web search (no directories), with website and contact page.
2. **Jaanch** writes `audit.csv` / `audit.md`: opens every site and checks https, mobile viewport, WhatsApp button, online booking, Google Maps, reviews, search description, footer year and enquiry form; scores each business 0-10.
3. **Dastak** writes `pitches.md` / `pitches.csv`: a Hinglish WhatsApp message and an English email per business, built on its real gap and your matching service.
4. **Peecha** writes `followups.md`, `followup_plan.csv` (day 3 / 7 / 14) and `aaj_ka_plan.md`.

Everything lands in `client/<date>-<niche>/`. Nothing is sent: send each message yourself, one by one. Don't bulk-message on WhatsApp, and stop when someone says no.

## 5. Change it

Each agent is a plain text file in `.claude/agents/`. Open it in any editor, change the rules under the `---` block (which businesses to skip, pitch language and length, follow-up days), save. Gap weights live in `.claude/client/jaanch.py` (`WEIGHT`).

## 6. FAQ

- `claude: command not found` → open a new terminal; see https://code.claude.com/docs/en/troubleshoot-install
- `/client` not found → run `claude` in the folder that contains `.claude`.
- Asked for permission on every step → you did not trust the folder; restart `claude` and answer Yes. Allow web search when asked.
- `python3: command not found` (Windows) → install Python, open a new terminal, allow `python` if asked.
- Too few leads → widen the area or change the niche wording.
- A site shows "down" but opens in your browser → some sites block bots; check it yourself and don't pitch that gap.

## 7. WhatsApp (Relay) + Google Meet: optional

Skip this and the first four agents work as before.

**Relay (WhatsApp Business API + CRM)**
1. Create a Relay account, a project and an API key (`rk_...`). Start on a **sandbox number**: nothing reaches a real customer.
2. Don't put the key in a file. Before you run `claude`: `export RELAY_API_KEY=rk_xxxxxxxx` (and `export RELAY_BASE_URL=...` if you self-host). The pack's `.mcp.json` connects the `relay` MCP server; `/mcp` inside `claude` should show it connected.
3. For a real number, create and get approved two WhatsApp templates: `client_intro` (`{{1}}` business name, `{{2}}` its gap) and `client_followup`. Put `relay_number:`, `relay_intro_template:` and `relay_followup_template:` in `profile.txt`. The sandbox has `hello_world` (en_US).
4. Run `/client "dentists Kondapur" profile.txt 7 send`. Dastak writes `outbox.csv`; `/client` shows it and asks "Send these 7?". Answer `yes`, `only 1,3` or `no`. Only what you OK goes out.
5. Later: `/client followup` (today's follow-ups into the outbox), `/client report` (Hisaab tags leads in the CRM and writes `report-<date>.md`).

**Google Meet booking (Milan)**
1. Go to https://script.google.com, create a new project and paste `.claude/client/meet_booker.gs`.
2. Change `SECRET` at the top to a long random string; adjust time zone and working hours if needed.
3. **Services +** → add **Google Calendar API**.
4. **Deploy → New deployment → Web app**, execute as **Me**, access **Anyone**. Allow the Google permission prompt with your account and copy the web app URL.
5. Copy `.env.example` to `.env` in the pack folder and fill `MEET_BOOKER_URL` and `MEET_BOOKER_SECRET`. Never share `.env`.
6. Check: `python3 .claude/client/meet.py free` lists your free slots.
7. When a lead says yes: `/client book "<business>"`. Milan offers 3 slots (outbox → your OK → send). After they reply with a number, run it again: Milan creates the Calendar event with a Meet link, puts the link message in the outbox and marks the lead `booked` in the CRM. Without the script, Milan gives you a Google Calendar link to open, tick "Add Google Meet" and save.

**Rules:** your OK on every batch, max 20 sends a day per number, approved template for every first message, nothing more to anyone who says no or stop.

---

## n8n version (optional)

Claude Code ki jagah n8n use karna hai? `n8n/Client_Machine.json` import karo aur `n8n/N8N_SETUP.md` ke 7 steps follow karo (Google Maps key + Gemini key).
Prefer n8n? Import `n8n/Client_Machine.json` and follow `n8n/N8N_SETUP.md`.

## Apne business ke liye ye agents setup karwane hain? Free call book karo

👉 https://calendar.google.com/calendar/appointments/schedules/AcZssZ2ZI6Dqh2h1_ZDYvYyeQvzmzxSRp9yCcr0mHPj0WDpbplw-pbnv-e_5B6NI8tjpjhDK8GYfs2ol
