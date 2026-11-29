#!/usr/bin/env python3
"""Send the Circle #4 invites through Resend (yourcompany.com is verified there, Pro plan).

python3 send_resend.py --test   → the 3 versions (A, B, C) to Tarek only, subject starts with [TEST]
python3 send_resend.py --all    → everyone in send-manifest.json, one email each; sent-resend.json remembers who got one

Asks for the Resend API key (hidden); nothing is saved. Run build.py first.
From/Reply-To = host@yourcompany.com, so replies land in his inbox. These do NOT appear in his Gmail Sent folder.
Both photos go as inline images (cid:photo = Tarek, cid:guest = the guest), plus a plain-text copy.
"""
import base64, getpass, html as ihtml, json, os, pathlib, re, sys, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).parent
FROM = "Host Name <host@yourcompany.com>"
REPLY_TO = "host@yourcompany.com"
TEST_TO = "host@yourcompany.com"
IMAGES = {"photo": HERE / "tarek-round.jpg", "guest": HERE / "guest-round.jpg"}

mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode not in ("--test", "--all"):
    sys.exit(__doc__)

manifest = json.loads((HERE / "send-manifest.json").read_text())
log_path = HERE / "sent-resend.json"
sent = json.loads(log_path.read_text()) if log_path.exists() else {}
ATTACH = [dict(filename=f"{cid}.jpg", content=base64.b64encode(p.read_bytes()).decode(), content_id=cid) for cid, p in IMAGES.items()]


def body(m):
    h = (HERE / m["file"]).read_text()
    imgs = re.findall(r'src="data:image/jpeg;base64,[^"]+"', h)
    assert len(imgs) == 2, f"{m['file']}: expected 2 photos, found {len(imgs)}"
    h = h.replace(imgs[0], 'src="cid:photo"', 1)  # header photo comes first
    return h.replace(imgs[1], 'src="cid:guest"', 1)


def plain(h):
    t = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', r"\2: \1", h, flags=re.S)
    t = re.sub(r"<(br|/p|/div|/tr)[^>]*>", "\n", t)
    t = re.sub(r"<title>.*?</title>|<span style=\"display:none[^<]*</span>|<[^>]+>", "", t, flags=re.S)
    return re.sub(r"\n\s*\n+", "\n\n", ihtml.unescape(t)).strip()


for m in manifest:  # fail before asking for the key if any file is broken
    body(m)

if mode == "--test":
    jobs = [dict(next(m for m in manifest if m["version"] == v), to=TEST_TO) for v in "ABC"]
    for j in jobs:
        j["subject"] = f"[TEST {j['version']}] {j['subject']}"
else:
    jobs = [m for m in manifest if m["to"] not in sent]

key = os.environ.get("RESEND_API_KEY") or getpass.getpass("Resend API key: ").strip()
print(f"{len(jobs)} to send ({mode[2:]})")
if mode == "--all":
    answer = ""
    while answer not in ("yes", "no"):
        answer = input(f"Send all {len(jobs)}? (yes/no): ").strip().lower()
    if answer != "yes":
        raise SystemExit("Stopped. Nothing sent.")

ok = fail = 0
for m in jobs:
    h = body(m)
    payload = {"from": FROM, "to": [m["to"]], "reply_to": REPLY_TO, "subject": m["subject"],
               "html": h, "text": plain(h), "attachments": ATTACH}
    req = urllib.request.Request("https://api.resend.com/emails", data=json.dumps(payload).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            rid = json.loads(r.read())["id"]
        ok += 1
        print(f"  ✓ {m['n']:>3} {m['to']}  {rid}")
        if mode == "--all":
            sent[m["to"]] = rid
            log_path.write_text(json.dumps(sent, indent=1))
    except urllib.error.HTTPError as err:
        fail += 1
        print(f"  ✗ {m['n']:>3} {m['to']}  {err.code} {err.read().decode()[:200]}")
    time.sleep(0.6)  # Resend allows ~2 requests a second
print(f"DONE: {ok} sent, {fail} failed")
