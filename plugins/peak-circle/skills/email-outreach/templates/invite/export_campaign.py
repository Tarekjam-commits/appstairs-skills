#!/usr/bin/env python3
"""Turn the built Circle #4 emails into send_email_campaign calls (Peak tool, Resend key stays on the server).

python3 export_campaign.py → campaign/templates.json (versions A/B/C with {{greeting}}), campaign/images.json,
campaign/chunk-<n>.json (≤50 recipients, one version per chunk). Nothing is sent from here.
"""
import base64, json, pathlib, re
import build

HERE = pathlib.Path(__file__).parent
OUT = HERE / "campaign"; OUT.mkdir(exist_ok=True)
MARK = "__GREETING__"
versions = {}
for v in "ABC":
    h = build.email(v, MARK)
    h = h.replace(build.e(f"أهلاً {MARK}،"), "{{greeting}}")
    assert "{{greeting}}" in h and MARK not in h, v
    imgs = re.findall(r'src="data:image/jpeg;base64,[^"]+"', h)
    assert len(imgs) == 2
    h = h.replace(imgs[0], 'src="cid:photo"', 1).replace(imgs[1], 'src="cid:guest"', 1)
    versions[v] = {"subject": build.SUBJECT, "html": h}
(OUT / "templates.json").write_text(json.dumps(versions, ensure_ascii=False))
images = [{"cid": "photo", "filename": "tarek.jpg", "content_base64": base64.b64encode((HERE / "tarek-round.jpg").read_bytes()).decode()},
          {"cid": "guest", "filename": "ragab.jpg", "content_base64": base64.b64encode((HERE / "guest-round.jpg").read_bytes()).decode()}]
(OUT / "images.json").write_text(json.dumps(images))
man = json.load(open(HERE / "send-manifest.json"))
chunks = []
for v in "ABC":
    rs = [{"email": m["to"], "version": v, "vars": {"greeting": f"أهلاً {m['first']}،" if m["first"] else "أهلاً بيك،"}} for m in man if m["version"] == v]
    for i in range(0, len(rs), 50):
        chunks.append(rs[i:i + 50])
for n, c in enumerate(chunks, 1):
    (OUT / f"chunk-{n}.json").write_text(json.dumps(c, ensure_ascii=False))
print({v: len(versions[v]["html"]) for v in versions}, "chunks:", [len(c) for c in chunks], "total", sum(map(len, chunks)))
