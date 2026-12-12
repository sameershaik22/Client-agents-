#!/usr/bin/env python3
"""Client Machine · jaanch.py: checks each lead's website and writes audit.csv.

Only facts it can see in the page's own HTML (no guessing):
  site_up, https, load_s, mobile_ready (viewport tag), whatsapp_button (wa.me / api.whatsapp),
  booking (book/appointment form or link), maps (Google Maps embed/link), reviews (testimonial/review words
  or a review widget), title_ok, meta_description, copyright_year, contact_form.
Then a gap list and an opportunity score 0-10 (more gaps = better pitch).

usage: python3 .claude/client/jaanch.py audit <leads.csv> --out <folder> [--asof YYYY-MM-DD]
Standard library only (Python 3.8+). Works on Mac, Windows and Linux.
"""
import csv, datetime as dt, os, re, ssl, sys, time, urllib.request, urllib.error

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"

GAP_TEXT = {
    "no_website": "Website hi nahi hai (sirf listing pe)",
    "site_down": "Website khul nahi rahi",
    "no_https": "Site pe https (lock) nahi hai",
    "slow": "Site dheere khulti hai",
    "not_mobile": "Phone pe theek se nahi dikhti (mobile viewport nahi)",
    "no_whatsapp": "WhatsApp button nahi hai",
    "no_booking": "Online booking / appointment ka option nahi",
    "no_maps": "Google Maps location nahi lagi",
    "no_reviews": "Reviews / testimonials site pe nahi",
    "no_meta": "Google search ke liye description nahi",
    "old_year": "Footer ka saal purana hai (site update nahi hui)",
    "no_contact_form": "Contact / enquiry form nahi",
}
WEIGHT = {"no_website": 6, "site_down": 5, "not_mobile": 2, "no_whatsapp": 2, "no_booking": 2, "slow": 1,
          "no_https": 1, "no_maps": 1, "no_reviews": 1, "no_meta": 1, "old_year": 1, "no_contact_form": 1}


def fetch(url, timeout=20):
    if not re.match(r"^https?://", url):
        url = "https://" + url
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-IN,en;q=0.9"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            body = r.read(2_500_000).decode("utf-8", "replace")
            return r.status, r.geturl(), round(time.time() - t0, 1), body, ""
    except ssl.SSLError as e:
        if url.startswith("https://"):
            return fetch("http://" + url[8:], timeout)
        return 0, url, round(time.time() - t0, 1), "", f"ssl: {e}"
    except urllib.error.HTTPError as e:
        return e.code, url, round(time.time() - t0, 1), "", f"http {e.code}"
    except Exception as e:  # DNS, timeout, refused
        if url.startswith("https://") and "timed out" not in str(e):
            s, u, t, b, err = fetch("http://" + url[8:], timeout)
            if s:
                return s, u, t, b, err
        return 0, url, round(time.time() - t0, 1), "", type(e).__name__ + ": " + str(e)[:80]


def check(html, final_url, load_s, asof_year):
    h = html.lower()
    f = {
        "https": final_url.startswith("https://"),
        "mobile_ready": bool(re.search(r'<meta[^>]+name=["\']?viewport', h)),
        "whatsapp_button": bool(re.search(r"wa\.me/|api\.whatsapp\.com|whatsapp://send|web\.whatsapp\.com/send", h)),
        "booking": bool(re.search(r"book (an |your )?appointment|book now|appointment|schedule (a|your) |booking|calendly|practo\.com/.+book|setmore|simplybook|zoho bookings", h)),
        "maps": bool(re.search(r"google\.[a-z.]+/maps|maps\.google|goo\.gl/maps|maps\.app\.goo\.gl", h)),
        "reviews": bool(re.search(r"testimonial|review|what our (patients|clients|customers) say|google rating|★|elfsight|trustindex", h)),
        "title_ok": bool(re.search(r"<title>\s*[^<\s][^<]{3,}</title>", h)),
        "meta_description": bool(re.search(r'<meta[^>]+name=["\']?description["\']?[^>]+content=["\'][^"\']{20,}', h)),
        "contact_form": bool(re.search(r"<form[\s\S]{0,4000}?(name|phone|mobile|email)[\s\S]{0,4000}?</form>", h)),
    }
    years = [int(y) for m in re.findall(r"(?:©|&copy;|&#169;|copyright)([^<]{0,40})", h)
             for y in re.findall(r"\b(20[0-3]\d)\b", m)]
    f["copyright_year"] = max(years) if years else ""
    gaps = []
    if not f["https"]: gaps.append("no_https")
    if load_s > 6: gaps.append("slow")
    if not f["mobile_ready"]: gaps.append("not_mobile")
    if not f["whatsapp_button"]: gaps.append("no_whatsapp")
    if not f["booking"]: gaps.append("no_booking")
    if not f["maps"]: gaps.append("no_maps")
    if not f["reviews"]: gaps.append("no_reviews")
    if not f["meta_description"]: gaps.append("no_meta")
    if f["copyright_year"] and f["copyright_year"] < asof_year - 1: gaps.append("old_year")
    if not f["contact_form"]: gaps.append("no_contact_form")
    return f, gaps


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] != "audit":
        sys.exit(__doc__)
    leads, out, asof = a[1], ".", dt.date.today().isoformat()
    if "--out" in a: out = a[a.index("--out") + 1]
    if "--asof" in a: asof = a[a.index("--asof") + 1]
    os.makedirs(out, exist_ok=True)
    rows = list(csv.DictReader(open(leads, encoding="utf-8-sig")))
    if not rows or "name" not in rows[0] or "website" not in rows[0]:
        sys.exit("missing columns: leads.csv needs at least name, website")
    year = int(asof[:4])
    cols = ["name", "area", "website", "final_url", "site_up", "http_status", "load_s", "https", "mobile_ready",
            "whatsapp_button", "booking", "maps", "reviews", "title_ok", "meta_description", "contact_form",
            "copyright_year", "gaps", "gap_text", "opportunity", "error"]
    res = []
    for r in rows:
        site = (r.get("website") or "").strip()
        o = {k: "" for k in cols}
        o.update(name=r["name"].strip(), area=(r.get("area") or "").strip(), website=site)
        if not site or site.lower() in ("none", "no", "-", "n/a"):
            gaps = ["no_website"]
            o.update(site_up="no", gaps="no_website")
        else:
            status, final, load_s, html, err = fetch(site)
            o.update(final_url=final, http_status=status, load_s=load_s, error=err)
            if not status or status >= 400 or len(html) < 200:
                gaps = ["site_down"]
                o.update(site_up="no")
            else:
                f, gaps = check(html, final, load_s, year)
                o.update(site_up="yes", **{k: ("yes" if v is True else "no" if v is False else v) for k, v in f.items()})
        o["gaps"] = ";".join(gaps)
        o["gap_text"] = " | ".join(GAP_TEXT[g] for g in gaps)
        o["opportunity"] = min(10, sum(WEIGHT[g] for g in gaps))
        res.append(o)
        print(f"{o['name'][:40]:40} {o['site_up'] or 'no':3} gaps={len(gaps)} score={o['opportunity']}", flush=True)
    res.sort(key=lambda x: -int(x["opportunity"]))
    with open(os.path.join(out, "audit.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(res)
    print(f"wrote {os.path.join(out, 'audit.csv')} · {len(res)} leads · "
          f"{sum(1 for x in res if x['site_up'] != 'yes')} without a working site")


if __name__ == "__main__":
    main()
