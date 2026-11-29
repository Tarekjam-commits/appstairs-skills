#!/usr/bin/env python3
"""Send the Circle #3 follow-up emails from Tarek's own Gmail (host@yourcompany.com), so they land in his Sent folder.

python3 send_gmail.py
  1. asks for a Google app password (hidden, never saved): myaccount.google.com/apppasswords
  2. sends 2 tests to Tarek ([TEST] thank-you + [TEST] missed-you)
  3. asks "Send all 36? (yes/no)" and only then sends, one email each, 1 s apart
sent-gmail.json remembers who got one, so running it again never sends twice.
Run build.py first. Pictures go as inline images (cid:), not the data: URLs Gmail would strip.
"""
import base64, getpass, html as ihtml, json, pathlib, re, smtplib, sys, time
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr

HERE = pathlib.Path(__file__).parent
SENDER = "host@yourcompany.com"
NAME = "Tarek Jamal"
IMAGES = {  # cid → file; build.py inlines these files as data: URLs, we swap them for cid: here
    "photo": HERE / "tarek-240.jpg",
    "guest-office": HERE / "guest-office.jpg",
}
DATA = {cid: "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode() for cid, p in IMAGES.items()}
manifest = json.loads((HERE / "send-manifest.json").read_text())
log_path = HERE / "sent-gmail.json"
sent = json.loads(log_path.read_text()) if log_path.exists() else {}


def body(m):
    h = (HERE / m["file"]).read_text()
    used = []
    for cid, d in DATA.items():
        if d in h:
            h = h.replace(d, f"cid:{cid}")
            used.append(cid)
    assert "data:image" not in h, f"{m['file']} still has an inline data: image"
    return h, used


def plain(html_text):
    """Text copy for clients that skip the HTML: tags out, links kept."""
    t = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', r"\2: \1", html_text, flags=re.S)
    t = re.sub(r"<(br|/p|/div|/tr)[^>]*>", "\n", t)
    t = re.sub(r"<title>.*?</title>|<span style=\"display:none[^<]*</span>|<[^>]+>", "", t, flags=re.S)
    return re.sub(r"\n\s*\n+", "\n\n", ihtml.unescape(t)).strip()


def message(m, to, subject):
    h, used = body(m)
    root = MIMEMultipart("related")
    root["From"] = formataddr((NAME, SENDER))
    root["To"] = to
    root["Reply-To"] = SENDER
    root["Subject"] = subject
    alt = MIMEMultipart("alternative")
    alt.attach(MIMEText(plain(h), "plain", "utf-8"))
    alt.attach(MIMEText(h, "html", "utf-8"))
    root.attach(alt)
    for cid in used:
        img = MIMEImage(IMAGES[cid].read_bytes(), "jpeg", name=f"{cid}.jpg")
        img.add_header("Content-ID", f"<{cid}>")
        img.add_header("Content-Disposition", "inline", filename=f"{cid}.jpg")
        root.attach(img)
    return root


# check every email builds before asking for anything
for m in manifest:
    body(m)

password = getpass.getpass(f"App password for {SENDER}: ").replace(" ", "")
with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
    smtp.login(SENDER, password)
    print("Logged in.")
    if "--no-test" not in sys.argv:
        tests = [next(m for m in manifest if m["group"] == "came"), next(m for m in manifest if m["group"] == "missed")]
        for m in tests:
            smtp.send_message(message(m, SENDER, f"[TEST] {m['subject']}"))
        print(f"2 tests sent to {SENDER}. Open them in Gmail now.")
    jobs = [m for m in manifest if m["to"] not in sent]
    answer = ""
    while answer not in ("yes", "no"):  # an empty line (extra Enter from a paste) asks again
        answer = input(f"Send all {len(jobs)}? (yes/no): ").strip().lower()
    if answer != "yes":
        raise SystemExit("Stopped. Nothing else sent.")
    ok = fail = 0
    for i, m in enumerate(jobs, 1):
        try:
            smtp.send_message(message(m, m["to"], m["subject"]))
            sent[m["to"]] = time.strftime("%Y-%m-%d %H:%M:%S")
            log_path.write_text(json.dumps(sent, indent=1))
            ok += 1
            print(f"  ✓ {i:>2} {m['to']}")
        except smtplib.SMTPException as err:
            fail += 1
            print(f"  ✗ {i:>2} {m['to']}  {err}")
        time.sleep(1)
print(f"DONE: {ok} sent, {fail} failed")
