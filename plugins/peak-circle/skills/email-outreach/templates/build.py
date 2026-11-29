#!/usr/bin/env python3
"""Peak Circle #3 follow-up emails, one per guest. Drafts only — nothing is sent from here.

python3 build.py  → out/<seat>.html (one per person in people.json) + send-manifest.json + preview.html (picker)
came   = thanks · what we talked about + playbook · the guest's office · the 3 links promised live ·
         Circle #4 topic vote · next session.
missed = what you missed + playbook · what stopped you (one-tap replies) + the vote · next session.
Card layout (Tarek, 19 Nov: "make it like cards… better visual hierarchy, cleaner, more premium"):
every section is its own white card on a soft grey page, with a small coloured label over a bold title.
No gift this time (Tarek, 19 Nov). The vote lives on the Circle #4 booking page.
"""
import base64, html, os, pathlib
from urllib.parse import quote

HERE = pathlib.Path(__file__).parent
e = html.escape


def uri(name): return "data:image/jpeg;base64," + base64.b64encode((HERE / name).read_bytes()).decode()


PHOTO, GUEST_OFFICE = os.environ.get("PHOTO_URL") or uri("tarek-240.jpg"), os.environ.get("GUEST_OFFICE_URL") or uri("guest-office.jpg")
PLAYBOOK = os.environ.get("PLAYBOOK_URL", "<playbook link>")
CIRCLE = "https://letspeak.io/circle"
OFFICE = "https://letspeak.io/guest"
BIO = "https://letspeak.io/tarek"
REPLY_TO = "host@yourcompany.com"

FONT = "font-family:Inter,-apple-system,'Segoe UI',Tahoma,Roboto,Helvetica,Arial,sans-serif;"
INK, BODY, MUTED, LINE, ACCENT = "#0f172a", "#334155", "#64748b", "#e9ecf2", "#4f46e5"
BTN = f"display:inline-block;background-color:{INK};color:#ffffff;text-decoration:none;font-weight:700;font-size:15px;padding:12px 22px;border-radius:12px;"
BTN_WIDE = f"display:block;text-align:center;background-color:{INK};color:#ffffff;text-decoration:none;font-weight:700;font-size:15px;padding:14px 22px;border-radius:12px;"
GOLD = "display:inline-block;background-color:#f5b544;color:#111827;text-decoration:none;font-weight:700;font-size:15px;padding:12px 22px;border-radius:12px;"

RECAP = [
    "اكتبها لوحدك على ورقة وقلم، سيبها من 4 أيام لأسبوع، وارجع اكتبها أصدق.",
    "امسح كل «وبعدين» وحط مكانها «بس» أو «عشان كده»، وهي تبقى قصة.",
    "الـ AI يرتّب الكلام، لكن عمره ما يغيّر الحقيقة. الحقيقة بتيجي منك.",
]
PROMISED = [
    ("اللينك اللي وعدنا بيه", "https://example.com"),
    ("فيديو كتّاب South Park", "https://www.youtube.com/watch?v=vGUNqq3jVLg"),
    ("مو جودت على تخيل بودكاست", "https://www.youtube.com/watch?v=7A85xGv8C-A&t=1962s"),
]
TOPICS = [  # Circle #4 vote = the booking page's vote (Tarek, 19 Nov); same order as on the page
    "البراند الشخصي: إزاي الناس تعرفك وتثق فيك قبل ما تشتري منك",
    "ابني لايف: أداة تشيل عنك شغل بيتكرر، في ساعة ومن غير كود",
    "فريقك كله في مكان واحد: تتابع الشغل من غير ما تسأل كل شوية",
    "مصطلحات شارك تانك اللي بنسمعها ومش فاهمينها: التقييم والنسبة والـ Royalty ببساطة",
    "اقترح موضوع تاني",
]
# one tap = a ready reply to Tarek (mailto): what stopped them from coming
REASONS = ["الميعاد مكانش مناسب", "نسيت أو اتشغلت", "الموضوع مكانش يهمني أوي", "حاجة تانية"]


def mailto(subject, body=""):
    return f"mailto:{REPLY_TO}?subject={quote(subject)}" + (f"&body={quote(body)}" if body else "")


# ── building blocks ──────────────────────────────────────────────────────────

def gap(px=12):
    return f'<tr><td style="height:{px}px;line-height:{px}px;font-size:0;">&nbsp;</td></tr>'


def card(inner, pad="22px 24px", bg="#ffffff", border=LINE):
    """One section = one white card. Cards stack with a 12px gap on the grey page."""
    return (f'<tr><td style="background-color:{bg};border:1px solid {border};border-radius:18px;padding:{pad};'
            f'font-size:15px;line-height:1.7;color:{BODY};" align="right" dir="rtl">{inner}</td></tr>' + gap())


def head(label, title):
    """Small coloured label over a bold title: the hierarchy every card shares."""
    return (f'<div style="font-size:12px;font-weight:700;letter-spacing:0.3px;color:{ACCENT};">{label}</div>'
            f'<div style="font-size:18px;font-weight:800;color:{INK};line-height:1.45;padding:2px 0 12px;">{title}</div>')


def dot_list(items):
    rows = "".join(
        f'<tr><td valign="top" style="width:18px;padding:9px 0 0 8px;"><div style="width:7px;height:7px;border-radius:50%;background-color:{ACCENT};"></div></td>'
        f'<td style="padding:2px 0 8px;font-size:15px;color:{BODY};">{e(t)}</td></tr>' for t in items)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'


def link_rows(items):
    # each link is a quiet row with a chevron chip: easy to tap, reads like a list in an app
    rows = "".join(
        f'<a href="{e(u)}" style="display:block;text-decoration:none;border:1px solid {LINE};border-radius:12px;padding:12px 14px;margin-bottom:8px;background-color:#fafbfc;">'
        f'<span style="float:left;display:inline-block;width:24px;height:24px;line-height:24px;text-align:center;border-radius:50%;background-color:#eef2ff;color:{ACCENT};font-weight:800;font-size:14px;">‹</span>'
        f'<span style="font-size:15px;font-weight:700;color:{INK};">{e(t)}</span></a>' for t, u in items)
    return rows


def vote_rows():
    rows = "".join(
        f'<a href="{e(CIRCLE)}" style="display:block;text-decoration:none;border:1px solid {LINE};border-radius:12px;padding:11px 14px;margin-bottom:8px;background-color:#ffffff;">'
        f'<span style="display:inline-block;width:22px;height:22px;line-height:22px;text-align:center;border-radius:50%;background-color:#eef2ff;color:{ACCENT};font-weight:800;font-size:12px;margin-left:10px;">{i}</span>'
        f'<span style="font-size:14.5px;color:{INK};">{e(t)}</span></a>' for i, t in enumerate(TOPICS, 1))
    return rows


def header(badge):
    return (f'<tr><td align="center" bgcolor="#0b0d12" style="background-color:#0b0d12;border-radius:18px;padding:26px 24px 22px;">'
            f'<img src="{PHOTO}" width="64" height="64" alt="طارق جمال" style="display:block;width:64px;height:64px;border-radius:50%;border:3px solid rgba(255,255,255,0.9);object-fit:cover;">'
            f'<div style="font-size:15px;font-weight:700;color:#ffffff;margin-top:12px;">طارق جمال</div>'
            f'<div style="font-size:12px;color:#aab1c3;margin-top:2px;">Founder, Peak</div>'
            f'<div style="display:inline-block;margin-top:14px;padding:7px 14px;border-radius:999px;border:1px solid rgba(199,210,254,0.4);background-color:#161a24;'
            f'font-size:11px;font-weight:700;letter-spacing:1.2px;color:#c7d2fe;" dir="ltr">{badge}</div></td></tr>' + gap())


def next_card(extra=""):
    tile = (f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td align="center" style="width:52px;height:52px;border:1px solid {LINE};border-radius:12px;background-color:#ffffff;">'
            f'<div style="font-size:10px;font-weight:800;letter-spacing:1px;color:#ef4444;line-height:1.2;padding-top:6px;" dir="ltr">NOV</div>'
            f'<div style="font-size:20px;font-weight:800;color:{INK};line-height:1.1;padding-bottom:6px;">25</div></td></tr></table>')
    return card(
        head("الحلقة الجاية", "Peak Circle #4")
        + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td valign="middle" style="width:64px;">{tile}</td>'
          f'<td valign="middle" style="font-size:14.5px;color:{BODY};"><b style="color:{INK};">الأربع 25 نوفمبر</b><br>8 بالليل دبي · 6 القاهرة · 7 الرياض</td></tr></table>'
        + (f'<div style="font-size:14px;color:{MUTED};padding-top:12px;">{extra}</div>' if extra else "")
        + f'<div style="padding-top:14px;"><a href="{e(CIRCLE)}" style="{BTN_WIDE}">احجز كرسيك وصوّت على الموضوع</a></div>',
        bg="#f8f9ff", border="#e0e3ff")


def signature(note):
    return (f'<tr><td style="padding:6px 8px 4px;" align="right" dir="rtl">'
            f'<div style="font-size:15px;font-weight:700;color:{INK};">طارق جمال</div>'
            f'<div style="font-size:13px;color:{MUTED};">Founder, Peak · <a href="{BIO}" style="color:{MUTED};">مكتبي: letspeak.io/tarek</a></div></td></tr>'
            f'<tr><td style="padding:14px 8px 0;font-size:12px;line-height:1.6;color:#94a3b8;" align="right" dir="rtl">{note}</td></tr>')


def page(title, preheader, rows):
    return f"""<!doctype html><html dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><title>{title}</title></head>
<body style="margin:0;padding:0;background-color:#eef0f5;">
<span style="display:none;max-height:0;overflow:hidden;opacity:0">{preheader}</span>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#eef0f5;padding:24px 12px 32px;" dir="rtl"><tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;{FONT}">
{rows}
</table></td></tr></table></body></html>"""


# ── the two emails ───────────────────────────────────────────────────────────

def came(first, line=""):
    hi = f"أهلاً {first}،" if first else "أهلاً،"
    personal = (f'<div style="margin-top:14px;padding:12px 14px;background-color:#f5f5ff;border-right:3px solid #6366f1;border-radius:10px;color:{INK};font-size:14.5px;">{e(line)}</div>' if line else "")
    office = (f'<tr><td style="border:1px solid #f5b544;border-radius:18px;background-color:#111827;overflow:hidden;">'
              f'<a href="{OFFICE}"><img src="{GUEST_OFFICE}" width="520" alt="مكتب الضيف، وصلة، على Peak Street" style="display:block;width:100%;height:auto;border:0;border-radius:18px 18px 0 0;"></a>'
              f'<div style="padding:18px 22px 22px;" align="right" dir="rtl">'
              f'<div style="font-size:11px;font-weight:700;letter-spacing:1.4px;color:#f5b544;" dir="ltr" align="right">PEAK STREET</div>'
              f'<div style="font-size:18px;font-weight:800;color:#ffffff;padding:4px 0 6px;">مكتب الضيف اتفتح</div>'
              f'<div style="font-size:14.5px;line-height:1.7;color:#c9cdd8;padding-bottom:14px;">عايز مساعدة في قصتك أو البراند بتاعك؟ احجز ميعاد مع الضيف.</div>'
              f'<a href="{OFFICE}" style="{GOLD}">احجز مع الضيف</a></div></td></tr>' + gap())
    rows = (
        header("PEAK CIRCLE #3 · THANK YOU")
        + card(f'<div style="font-size:18px;font-weight:800;color:{INK};padding-bottom:6px;">{e(hi)}</div>'
               f'شكراً إنك كنت معانا امبارح في Peak Circle #3 مع اسم الضيف. اتكلمنا عن فن الحكي، وإزاي كلامك يسيب أثر.{personal}')
        + card(head("الخلاصة", "اللي اتكلمنا فيه") + dot_list(RECAP)
               + f'<div style="font-size:14px;color:{MUTED};padding:4px 0 14px;">الباقي بالتفصيل في الـ playbook.</div>'
               f'<a href="{e(PLAYBOOK)}" style="{BTN}">افتح الـ playbook</a>')
        + office
        + card(head("زي ما وعدناك", "اللينكات اللي اتكلمنا عنها") + link_rows(PROMISED))
        + card(head("إنتوا اللي بتختاروا", "موضوع Circle #4")
               + f'<div style="font-size:14px;color:{MUTED};padding-bottom:10px;">دوس على موضوع، صوّت واحجز كرسيك من نفس الصفحة:</div>' + vote_rows())
        + next_card("هات قصتك معاك.")
        + signature("وصلك الإيميل ده لأنك حضرت Peak Circle #3. أي سؤال، رد على الإيميل ده، هيوصلني أنا.")
    )
    return page("شكراً إنك كنت في Peak Circle #3", "اللي اتكلمنا فيه، الـ playbook، مكتب الضيف، واللينكات اللي وعدناك بيها", rows)


def missed(first):
    hi = f"أهلاً {first}،" if first else "أهلاً،"
    chips = "".join(
        f'<a href="{e(mailto("Peak Circle #3: " + r))}" style="display:inline-block;margin:0 0 8px 6px;padding:9px 14px;border-radius:999px;'
        f'border:1px solid #e0e3ff;background-color:#f5f6ff;color:{ACCENT};font-weight:700;font-size:14px;text-decoration:none;">{e(r)}</a>' for r in REASONS)
    rows = (
        header("PEAK CIRCLE #3 · WE MISSED YOU")
        + card(f'<div style="font-size:18px;font-weight:800;color:{INK};padding-bottom:6px;">{e(hi)}</div>'
               f'كان ليك كرسي امبارح في Peak Circle #3 مع اسم الضيف، وكنا مفتقدينك. الموضوع كان فن الحكي، وإزاي كلامك يسيب أثر.')
        + card(head("اللي فاتك", "الحلقة في سطرين") + dot_list(RECAP[0:2])
               + f'<div style="font-size:14px;color:{MUTED};padding:4px 0 14px;">الحلقة كلها في 5 صفحات، 15 دقيقة قراية، فيها طريقة الضيف خطوة بخطوة.</div>'
               f'<a href="{e(PLAYBOOK)}" style="{BTN}">افتح الـ playbook</a>')
        + card(head("سؤال سريع", "إيه اللي منعك تيجي؟")
               + f'<div style="font-size:14px;color:{MUTED};padding-bottom:10px;">دوس على واحدة، والرد هيوصلني أنا:</div><div>{chips}</div>')
        + card(head("إنتوا اللي بتختاروا", "موضوع Circle #4")
               + f'<div style="font-size:14px;color:{MUTED};padding-bottom:10px;">دوس على موضوع، صوّت واحجز كرسيك من نفس الصفحة:</div>' + vote_rows())
        + next_card()
        + signature("وصلك الإيميل ده لأنك حجزت كرسي في Peak Circle #3. لو كنت حضرت ومخدناش بالنا، أو مش عايز إيميلات تانية، رد وقولي.")
    )
    return page("كنا مفتقدينك في Peak Circle #3", "اللي فاتك في سطرين، ومحتاجين رأيك في الحلقة الجاية", rows)


SUBJECT = {"came": "شكراً إنك كنت في Peak Circle #3 (واللينكات اللي وعدناك بيها)", "missed": "كنا مفتقدينك في Peak Circle #3"}

if __name__ == "__main__":
    import json
    people = json.loads((HERE / "people.json").read_text())
    out = HERE / "out"; out.mkdir(exist_ok=True)
    manifest = []
    for x in people:
        h = came(x["first"], x.get("line", "")) if x["group"] == "came" else missed(x["first"])
        (out / f'{x["seat"]}.html').write_text(h)
        manifest.append(dict(seat=x["seat"], name=x["name"], to=x["email"], group=x["group"], subject=SUBJECT[x["group"]], file=f'out/{x["seat"]}.html'))
    (HERE / "send-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
    opts = "".join(
        f'<option value="{m["file"]}" data-s="{e(m["subject"])}" data-to="{e(m["to"])}">{"✅ Came" if m["group"] == "came" else "✉️ Missed"} · {e(m["name"])}</option>'
        for m in sorted(manifest, key=lambda m: (m["group"] != "came", m["name"].lower())))
    n_came = sum(m["group"] == "came" for m in manifest)
    (HERE / "preview.html").write_text(
        '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Circle 3 Emails</title><style>'
        "body{margin:0;background:#e2e5ec;font:14px/1.5 -apple-system,Segoe UI,sans-serif;padding:16px}"
        ".bar{max-width:560px;margin:0 auto 10px}select{width:100%;font-size:15px;padding:8px;border-radius:10px;border:1px solid #ccd}"
        "p{margin:6px 0;color:#555;font-size:12.5px}iframe{display:block;margin:0 auto;width:100%;max-width:560px;height:2300px;border:0;border-radius:12px;background:#eef0f5}</style></head><body>"
        f'<div class="bar"><b>{len(manifest)} emails</b> · {n_came} came · {len(manifest) - n_came} booked, didn\'t come<select id="pick">{opts}</select>'
        '<p id="meta"></p></div><iframe id="f"></iframe><script>'
        "const s=document.getElementById('pick'),f=document.getElementById('f'),m=document.getElementById('meta');"
        "function show(){const o=s.selectedOptions[0];f.src=o.value;m.innerHTML='<b>To:</b> '+o.dataset.to+' · <b>Subject:</b> '+o.dataset.s}"
        "s.onchange=show;show();</script></body></html>")
    print(len(manifest), "emails →", out)
