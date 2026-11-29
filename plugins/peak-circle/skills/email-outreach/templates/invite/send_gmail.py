#!/usr/bin/env python3
"""Send the Circle #4 invite emails from Tarek's Gmail (host@yourcompany.com), so they land in his Sent folder.

python3 send_gmail.py
  1. asks for a Google app password (hidden, never saved): myaccount.google.com/apppasswords
  2. sends 3 tests to Tarek ([TEST] A, B, C)
  3. asks "Send all N? (yes/no)" and only then sends, one email each, 1 s apart
sent-gmail.json remembers who got one, so running it again never sends twice.
Run build.py first. Both photos go as inline images (Gmail strips data: URLs).
"""
import getpass, html as ihtml, json, pathlib, re, smtplib, sys, time
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr

HERE = pathlib.Path(__file__).parent
SENDER = "host@yourcompany.com"
NAME = "Tarek Jamal"
IMAGES = {"photo": (HERE / "tarek-round.jpg").read_bytes(), "guest": (HERE / "guest-round.jpg").read_bytes()}
manifest = json.loads((HERE / "send-manifest.json").read_text())
log_path = HERE / "sent-gmail.json"
sent = json.loads(log_path.read_text()) if log_path.exists() else {}


def body(m):
    h = (HERE / m["file"]).read_text()
    imgs = re.findall(r'src="data:image/jpeg;base64,[^"]+"', h)
    assert len(imgs) == 2, f"{m['file']}: expected 2 photos, found {len(imgs)}"
    h = h.replace(imgs[0], 'src="cid:photo"', 1)  # header photo comes first
    return h.replace(imgs[1], 'src="cid:guest"', 1)


def plain(html_text):
    t = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', r"\2: \1", html_text, flags=re.S)
    t = re.sub(r"<(br|/p|/div|/tr)[^>]*>", "\n", t)
    t = re.sub(r"<title>.*?</title>|<span style=\"display:none[^<]*</span>|<[^>]+>", "", t, flags=re.S)
    return re.sub(r"\n\s*\n+", "\n\n", ihtml.unescape(t)).strip()


def message(m, to, subject):
    h = body(m)
    root = MIMEMultipart("related")
    root["From"] = formataddr((NAME, SENDER))
    root["To"] = to
    root["Reply-To"] = SENDER
    root["Subject"] = subject
    alt = MIMEMultipart("alternative")
    alt.attach(MIMEText(plain(h), "plain", "utf-8"))
    alt.attach(MIMEText(h, "html", "utf-8"))
    root.attach(alt)
    for cid, data in IMAGES.items():
        img = MIMEImage(data, "jpeg", name=f"{cid}.jpg")
        img.add_header("Content-ID", f"<{cid}>")
        img.add_header("Content-Disposition", "inline", filename=f"{cid}.jpg")
        root.attach(img)
    return root


for m in manifest:  # fail before logging in if any file is broken
    body(m)

password = getpass.getpass(f"App password for {SENDER}: ").replace(" ", "")
with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
    smtp.login(SENDER, password)
    print("Logged in.")
    if "--no-test" not in sys.argv:
        for v in "ABC":
            m = next(x for x in manifest if x["version"] == v)
            smtp.send_message(message(m, SENDER, f"[TEST {v}] {m['subject']}"))
        print(f"3 tests sent to {SENDER}. Open them in Gmail now.")
    jobs = [m for m in manifest if m["to"] not in sent]
    answer = ""
    while answer not in ("yes", "no"):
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
            print(f"  ✓ {i:>3} {m['to']}")
        except smtplib.SMTPException as err:
            fail += 1
            print(f"  ✗ {i:>3} {m['to']}  {err}")
        time.sleep(1)
print(f"DONE: {ok} sent, {fail} failed")
