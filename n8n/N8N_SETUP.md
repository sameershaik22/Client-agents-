# Client Machine · n8n version (no Claude Code needed)

Same 4 agents (Khoji, Jaanch, Dastak, Peecha) as one n8n workflow: `Client_Machine.json`.
Fill in one form (niche, area, how many) → Google Maps leads → website check → one pitch per lead → follow-up plan CSV.

## Hinglish

1. **n8n chalao.** Docker ho to (official docs: https://docs.n8n.io/hosting/installation/docker/):
   ```
   docker volume create n8n_data
   docker run -it --rm --name n8n -p 5678:5678 -e GENERIC_TIMEZONE="Asia/Kolkata" -e TZ="Asia/Kolkata" -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n
   ```
   Browser mein `http://localhost:5678` kholo, account banao. (n8n Cloud bhi chalega.)
2. **Workflow import karo:** naya workflow → upar right **⋯** menu → **Import from File** → `Client_Machine.json`.
3. **Google Maps key (Khoji ke liye):** Google Cloud Console mein project banao, billing on karo, **Places API (New)** enable karo, **Credentials → Create API key**.
   n8n mein **Google Maps search** node kholo → Credential → **Header Auth** naya banao:
   Name = `X-Goog-Api-Key`, Value = aapki key. (Docs: https://developers.google.com/maps/documentation/places/web-service/text-search)
4. **AI key (Dastak ke liye):** https://aistudio.google.com/apikey → **Create API Key**. n8n mein **AI Brain** node → Credential → **Google Gemini (PaLM) API** → API Key paste karo, Host default rehne do.
   (Docs: https://docs.n8n.io/integrations/builtin/credentials/googleai/)
5. **Your profile** node kholo: naam, services + price, proof, booking link apne daalo (sample "Ayaan / PixelChai" hata do).
6. **Execute workflow** dabao → form khulega → Niche `dentists`, Area `Kondapur, Hyderabad`, How many `10` → Submit.
7. Last node **Download CSV** se `client_machine.csv` download karo: har lead ka gap, WhatsApp pitch, tap-to-send link, email, aur day 0/3/7/14 ki dates. **Aaj ka plan** node batata hai aaj kisko pehle message karna hai.

Kuch bhi khud send nahi hota. WhatsApp link sirf chat kholta hai, bhejte aap ho.

## English

1. Run n8n (Docker command above, or n8n Cloud) and open `http://localhost:5678`.
2. New workflow → **⋯** menu → **Import from File** → `Client_Machine.json`.
3. Google Cloud: enable billing + **Places API (New)**, create an API key. In the **Google Maps search** node add a **Header Auth** credential: name `X-Goog-Api-Key`, value = your key.
4. Get a Gemini key at https://aistudio.google.com/apikey and add it as a **Google Gemini (PaLM) API** credential on the **AI Brain** node (keep the default host).
5. Put your own details in the **Your profile** node.
6. Click **Execute workflow**, fill the form (niche, area, how many), submit.
7. Download `client_machine.csv` from **Download CSV**. Nothing is sent; you send each message yourself.

## FAQ
- **Google Maps search: 403 / PERMISSION_DENIED** → Places API (New) not enabled, or billing off, or the key is restricted to other APIs.
- **400 "FieldMask"** → don't delete the `X-Goog-FieldMask` header in that node.
- **Write pitch error 429** → Gemini free tier limit hit. Lower "How many" or wait a minute.
- **Open website red on some sites** → that site blocks bots; the workflow keeps going and marks it.
- **Cost:** Google bills Places Text Search per request after its free monthly usage; check your Cloud billing page. Gemini has a free tier at AI Studio.

**Apne business ke liye ye agents setup karwane hain? Free call book karo:**
https://calendar.google.com/calendar/appointments/schedules/AcZssZ2ZI6Dqh2h1_ZDYvYyeQvzmzxSRp9yCcr0mHPj0WDpbplw-pbnv-e_5B6NI8tjpjhDK8GYfs2ol
