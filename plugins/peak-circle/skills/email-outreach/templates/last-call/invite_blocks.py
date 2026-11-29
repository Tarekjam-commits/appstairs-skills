#!/usr/bin/env python3
"""Peak Circle #4 invite (Mon 23 Nov, Circle is Wed 25 Nov).

Design = the Circle #3 follow-up card design (Tarek, 23 Nov: "more premium"): grey page, black header card,
each section its own white rounded card with a small coloured label over a bold title, date tile + wide button.

python3 build.py → out/<n>.html + send-manifest.json + preview-a/b/c.html
A = came to or booked a past Circle · B = Chatter owners · C = Peak users / past invitees.
List = invite-list.csv (from Peak › Circle · Contacts). Only the groups in INCLUDE are built. Nothing is sent from here.
"""
import base64, csv, html, json, pathlib, re

HERE = pathlib.Path(__file__).parent
e = html.escape


def uri(name): return "data:image/jpeg;base64," + base64.b64encode((HERE / name).read_bytes()).decode()


# round corners + ring are baked INTO the jpgs (Gmail drops border-radius on <img>); header photo must come first (send_gmail.py swaps in order)
PHOTO, GUEST = uri("tarek-round.jpg"), uri("guest-round.jpg")
NAVY, GOLD, SOFT = "#0f172a", "#f5b544", "#cbd2df"
BOOK = "https://letspeak.io/circle?utm_source=email&utm_medium=circle4_invite_{v}&utm_campaign=peak_circle"
BIO = "https://letspeak.io/tarek"

FONT = "font-family:Inter,-apple-system,'Segoe UI',Tahoma,Roboto,Helvetica,Arial,sans-serif;"
INK, BODY, MUTED, LINE, ACCENT = "#0f172a", "#334155", "#64748b", "#e9ecf2", "#4f46e5"
# Peak Blue button (Tarek, 23 Nov: "blue so it is more active and clickable")
BTN_WIDE = "display:block;text-align:center;background-color:#2E6BFF;color:#ffffff;text-decoration:none;font-weight:800;font-size:16px;padding:15px 22px;border-radius:12px;"

TOPIC = "إزاي تبني Personal Brand تفتحلك فرص أكتر؟"
LEARN = [  # from the Circle #4 booking page (bold part · rest); «10K» written in Arabic so it can't flip in RTL
    ("خريطة أول 10 آلاف فولور", "الطريق خطوة بخطوة من تجربة الضيف"),
    ("ساعة في الأسبوع", "إزاي تعمل كونتنت ويومك زحمة"),
    ("خطة البداية", "موضوعك، جمهورك، والمنصة اللي هتبدأ عليها"),
]
SUBJECT = "دعوة الأربع ده لـ Peak Circle: " + TOPIC
INCLUDE = {"A · Came to a Circle", "A · Booked a Circle", "B · Chatter owner", "C · Peak user / past invitee"}
V = {
    "A": dict(opener="زي ما متعودين، بنتقابل أونلاين كل أربع في Peak Circle، مجتمع بيكبر من ناس بتحب تتعلم من بعض. الأربع ده ضيفنا اسم الضيف، وهيبقى حلو لو تكون معانا.",
              footer="وصلك الإيميل ده لأنك حجزت أو اتعزمت على Peak Circle قبل كده. مش عايز إيميلات تانية؟ رد وقولي."),
    "B": dict(opener="أنا طارق، مؤسس Chatter. كل أربع بنتقابل أونلاين في Peak Circle، مجتمع بيكبر من ناس بتحب تتعلم من بعض وتشارك تجاربها. الأربع ده ضيفنا اسم الضيف، وحابين تكون معانا.",
              footer="وصلك الإيميل ده لأنك بتستخدم Chatter. مش عايز إيميلات زي دي؟ رد وقولي."),
    "C": dict(opener="أنا طارق، مؤسس Peak. كل أربع بنتقابل أونلاين في Peak Circle، مجتمع بيكبر من ناس بتحب تتعلم من بعض وتشارك تجاربها. الأربع ده ضيفنا اسم الضيف، وحابين تكون معانا.",
              footer="وصلك الإيميل ده لأنك سجلت على Peak أو اتعزمت على Peak Circle قبل كده. مش عايز إيميلات تانية؟ رد وقولي."),
}
GENERIC = re.compile(r"^(admin|lab|info|support|budget|stanford|matrbu|ramasat|catmer|cunzite|dr|the|mr|mrs)$", re.I)


# names that came out as companies or glued words → fixed by hand, or "" = «أهلاً بيك»
FIX = {}  # fix odd first names here, e.g. {"Ahmedx": "Ahmed"}


def first_name(row):
    f = _first(row)
    return FIX.get(f, f)


def _first(row):
    if row["First"]:
        return row["First"]
    w = (row["Name"] or "").strip().split()
    if not w:
        return ""
    f = w[0]
    if GENERIC.match(f) or len(f) < 3 or not re.match(r"^[A-Za-z؀-ۿ]+$", f):
        return ""
    if len(w) > 1 and w[1].lower() in ("clinic", "center", "medical", "beauty", "modern", "al", "life", "reload", "chic", "point", "joelle", "gourmet", "baby"):
        return ""
    return f.capitalize() if f.isascii() else f


# ── building blocks (same as circle3-followup/build.py) ─────────────────────

def gap(px=12):
    return f'<tr><td style="height:{px}px;line-height:{px}px;font-size:0;">&nbsp;</td></tr>'


def card(inner, pad="22px 24px", bg="#ffffff", border=LINE):
    return (f'<tr><td style="background-color:{bg};border:1px solid {border};border-radius:18px;padding:{pad};'
            f'font-size:15px;line-height:1.7;color:{BODY};" align="right" dir="rtl">{inner}</td></tr>' + gap())


def head(label, title):
    return (f'<div style="font-size:12px;font-weight:700;letter-spacing:0.3px;color:{ACCENT};">{label}</div>'
            f'<div style="font-size:18px;font-weight:800;color:{INK};line-height:1.45;padding:2px 0 12px;">{title}</div>')


def numbered(items):
    """Number chip · bold lead line · muted detail under it: one glance shows the 3 takeaways."""
    rows = "".join(
        f'<tr><td valign="top" style="width:44px;padding:{0 if i == 1 else 16}px 0 0 12px;">'
        f'<div style="width:32px;height:32px;line-height:32px;text-align:center;border-radius:10px;background-color:#eef2ff;color:{ACCENT};font-weight:800;font-size:15px;">{i}</div></td>'
        f'<td valign="top" style="padding:{0 if i == 1 else 16}px 0 0;">'
        f'<div style="font-size:15.5px;font-weight:800;color:{INK};line-height:1.45;">{e(b)}</div>'
        f'<div style="font-size:14px;color:{MUTED};line-height:1.6;">{e(d)}</div></td></tr>'
        for i, (b, d) in enumerate(items, 1))
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'


def header(badge):
    return (f'<tr><td align="center" bgcolor="#0b0d12" style="background-color:#0b0d12;border-radius:18px;padding:26px 24px 22px;">'
            f'<img src="{PHOTO}" width="64" height="64" alt="طارق جمال" style="display:block;width:64px;height:64px;border:0;">'
            f'<div style="font-size:15px;font-weight:700;color:#ffffff;margin-top:12px;">طارق جمال</div>'
            f'<div style="font-size:12px;color:#aab1c3;margin-top:2px;">Founder, AppStairs</div>'
            f'<div style="font-size:11px;color:#7d8496;margin-top:2px;">The product studio behind Peak and Chatter</div>'
            f'<div style="display:inline-block;margin-top:14px;padding:7px 14px;border-radius:999px;border:1px solid rgba(199,210,254,0.4);background-color:#161a24;'
            f'font-size:11px;font-weight:700;letter-spacing:1.2px;color:#c7d2fe;" dir="ltr">{badge}</div></td></tr>' + gap())


def guest_card():
    """The hero of the email: dark navy + gold (like the guest's office card in #3). Topic → guest → AI line → story."""
    return (
        f'<tr><td bgcolor="{NAVY}" style="background-color:{NAVY};border:1px solid {GOLD};border-radius:18px;padding:24px 24px 22px;" align="right" dir="rtl">'
        f'<div style="font-size:11px;font-weight:800;letter-spacing:1.6px;color:{GOLD};" dir="ltr" align="right">THIS WEEK\'S GUEST</div>'
        f'<div style="font-size:21px;font-weight:800;color:#ffffff;line-height:1.45;padding:6px 0 18px;">{e(TOPIC)}</div>'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid #26304a;"><tr>'
        f'<td valign="middle" style="width:84px;padding-top:18px;"><img src="{GUEST}" width="72" height="72" alt="اسم الضيف" style="display:block;width:72px;height:72px;border:0;"></td>'
        f'<td valign="middle" align="right" style="padding:18px 4px 0 0;">'
        f'<div style="font-size:19px;font-weight:800;color:#ffffff;">اسم الضيف</div>'
        f'<div style="font-size:13px;color:{SOFT};padding-top:2px;">ضيف Peak Circle #4</div>'
        f'</td></tr></table>'
        f'<div style="padding:16px 0 10px;"><span style="display:inline-block;padding:7px 14px;border-radius:999px;background-color:{GOLD};color:#111827;font-size:14.5px;font-weight:800;">بنى سيستم بالـ AI في المقاولات</span></div>'
        f'<div style="font-size:14.5px;color:{SOFT};line-height:1.7;">مجال قليلين اللي بيظهروا فيه، وبنى بيه اسمه وفرص شغل في وقت قصير.</div>'
        f'</td></tr>' + gap())


def when_card(v):
    tile = (f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td align="center" style="width:52px;height:52px;border:1px solid {LINE};border-radius:12px;background-color:#ffffff;">'
            f'<div style="font-size:10px;font-weight:800;letter-spacing:1px;color:#ef4444;line-height:1.2;padding-top:6px;" dir="ltr">NOV</div>'
            f'<div style="font-size:20px;font-weight:800;color:{INK};line-height:1.1;padding-bottom:6px;">25</div></td></tr></table>')
    return card(
        head("الميعاد", "الأربع ده، أونلاين ومجاناً")
        + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td valign="middle" style="width:64px;">{tile}</td>'
          f'<td valign="middle" style="font-size:14.5px;color:{BODY};"><b style="color:{INK};">الأربع 25 نوفمبر</b><br>6 بالليل القاهرة · 7 الرياض · 8 دبي</td></tr></table>'
        + f'<div style="padding-top:16px;"><a href="{e(BOOK.format(v=v.lower()))}" style="{BTN_WIDE}">احجز كرسيك</a></div>'
        + f'<div style="font-size:13px;color:{MUTED};padding-top:10px;" align="center">لو حجزت خلاص، يبقى نشوفك الأربع.</div>')


def signature(note):
    return (f'<tr><td style="padding:6px 8px 4px;" align="right" dir="rtl">'
            f'<div style="font-size:15px;font-weight:700;color:{INK};">طارق جمال</div>'
            f'<div style="font-size:13px;color:{MUTED};">Founder, AppStairs · <a href="{BIO}" style="color:{MUTED};">مكتبي: letspeak.io/tarek</a></div></td></tr>'
            f'<tr><td style="padding:14px 8px 0;font-size:12px;line-height:1.6;color:#94a3b8;" align="right" dir="rtl">{note}</td></tr>')


def page(title, preheader, rows):
    return f"""<!doctype html><html dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><title>{title}</title></head>
<body style="margin:0;padding:0;background-color:#eef0f5;">
<span style="display:none;max-height:0;overflow:hidden;opacity:0">{preheader}</span>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#eef0f5;padding:24px 12px 32px;" dir="rtl"><tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;{FONT}">
{rows}
</table></td></tr></table></body></html>"""


def email(v, first):
    c = V[v]
    hi = f"أهلاً {first}،" if first else "أهلاً بيك،"
    rows = (
        header("PEAK CIRCLE #4 · WED 25 NOV")
        + card(f'<div style="font-size:18px;font-weight:800;color:{INK};padding-bottom:6px;">{e(hi)}</div>{e(c["opener"])}')
        + guest_card()
        + card(head("هتطلع بإيه", "3 حاجات تاخدها معاك") + numbered(LEARN))
        + when_card(v)
        + signature(e(c["footer"]))
    )
    return page(e(SUBJECT), e(f"اسم الضيف بنى سيستم بالـ AI في المقاولات، وبنى بيه اسمه. الأربع 6 بالليل القاهرة، أونلاين ومجاناً"), rows)


if __name__ == "__main__":
    rows = [r for r in csv.DictReader(open(HERE / "invite-list.csv")) if r["Group"] in INCLUDE]
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for f in out.glob("*.html"):
        f.unlink()
    manifest = []
    for n, r in enumerate(rows, 1):
        v, first = r["Version"], first_name(r)
        (out / f"{n}.html").write_text(email(v, first))
        manifest.append(dict(n=n, to=r["Email"], version=v, group=r["Group"], first=first, subject=SUBJECT, file=f"out/{n}.html"))
    (HERE / "send-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
    for v, sample in (("A", "سلمى"), ("B", "مروة"), ("C", "Ahmed")):
        (HERE / f"preview-{v.lower()}.html").write_text(email(v, sample))
    print({v: sum(m["version"] == v for m in manifest) for v in "ABC"}, "total", len(manifest), "· no first name:", sum(not m["first"] for m in manifest))
