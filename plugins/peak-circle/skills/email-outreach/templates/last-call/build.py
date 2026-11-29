#!/usr/bin/env python3
"""Circle #4 reminder to people who booked an earlier Circle and never came. NOT SENT.

Same card template as the Circle #4 invite (invite_blocks.py = a copy of circle4-outreach/build.py).
Simple: hello card → guest card → when card with ONE blue button → "not my topic" card (mailto to Tarek: which topic?).

python3 build.py → out/<n>.html, preview.html, campaign/templates.json + images.json + chunk-1.json
Send = Peak send_email_campaign, campaign 'circle4-missed-reminder', test first, send only on Tarek's yes.
"""
import base64, json, pathlib, re
from urllib.parse import quote
import invite_blocks as ib

HERE = pathlib.Path(__file__).parent
e = ib.html.escape
BOOK = "https://letspeak.io/circle?utm_source=email&utm_medium=circle4_missed_reminder&utm_campaign=peak_circle"
SUBJECT = "دعوة بكرة لـ Peak Circle: " + ib.TOPIC
PRE = "اسم الضيف بكرة الأربع 6 بالليل القاهرة، أونلاين ومجاناً"
OPENER = "كنت حاجز معانا في Peak Circle قبل كده وماعرفتش تيجي. بكرة فيه واحدة جديدة، وهيبقى حلو لو تكون معانا."
FOOTER = "وصلك الإيميل ده لأنك حجزت Peak Circle قبل كده. مش عايز إيميلات تانية؟ رد وقولي."
TOPIC_MAIL = ("mailto:host@yourcompany.com?subject=" + quote("Peak Circle: الموضوع اللي يهمني")
              + "&body=" + quote("الموضوع اللي نفسي نتكلم فيه في Peak Circle:\n\n"))
BTN_OUTLINE = ("display:block;text-align:center;background-color:#ffffff;color:#2E6BFF;text-decoration:none;font-weight:800;"
               "font-size:15px;padding:13px 22px;border-radius:12px;border:2px solid #2E6BFF;")


def guest_card():
    """The invite's guest card as is (photo on the right), two moves (Tarek, 24 Nov):
    «ضيف Peak Circle #4» goes to the top label; the AI line (gold text, no pill) under his name, the story line right under it."""
    NAVY, GOLD, SOFT = ib.NAVY, ib.GOLD, ib.SOFT
    return (
        f'<tr><td bgcolor="{NAVY}" style="background-color:{NAVY};border:1px solid {GOLD};border-radius:18px;padding:24px 24px 22px;" align="right" dir="rtl">'
        f'<div style="font-size:13px;font-weight:800;color:{GOLD};" align="right">ضيف Peak Circle #4</div>'
        f'<div style="font-size:21px;font-weight:800;color:#ffffff;line-height:1.45;padding:6px 0 18px;">{e(ib.TOPIC)}</div>'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid #26304a;"><tr>'
        f'<td valign="middle" style="width:84px;padding-top:18px;"><img src="{ib.GUEST}" width="72" height="72" alt="اسم الضيف" style="display:block;width:72px;height:72px;border:0;"></td>'
        f'<td valign="middle" align="right" style="padding:18px 4px 0 0;">'
        f'<div style="font-size:19px;font-weight:800;color:#ffffff;">اسم الضيف</div>'
        f'<div style="font-size:14.5px;font-weight:800;color:{GOLD};line-height:1.5;padding-top:4px;">بنى سيستم بالـ AI في المقاولات</div>'
        f'<div style="font-size:13.5px;color:{SOFT};line-height:1.6;padding-top:4px;">مجال قليلين اللي بيظهروا فيه، وبنى بيه اسمه وفرص شغل في وقت قصير.</div>'
        f'</td></tr></table>'
        f'</td></tr>' + ib.gap())


def when_card():
    tile = (f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td align="center" style="width:52px;height:52px;border:1px solid {ib.LINE};border-radius:12px;background-color:#ffffff;">'
            f'<div style="font-size:10px;font-weight:800;letter-spacing:1px;color:#ef4444;line-height:1.2;padding-top:6px;" dir="ltr">NOV</div>'
            f'<div style="font-size:20px;font-weight:800;color:{ib.INK};line-height:1.1;padding-bottom:6px;">25</div></td></tr></table>')
    return ib.card(
        ib.head("الميعاد", "بكرة الأربع، أونلاين ومجاناً")
        + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td valign="middle" style="width:64px;">{tile}</td>'
          f'<td valign="middle" style="font-size:14.5px;color:{ib.BODY};"><b style="color:{ib.INK};">الأربع 25 نوفمبر</b><br>6 بالليل القاهرة · 7 الرياض · 8 دبي</td></tr></table>'
        + f'<div style="padding-top:16px;"><a href="{e(BOOK)}" style="{ib.BTN_WIDE}">احجز كرسيك</a></div>')


def topic_card():
    return ib.card(
        ib.head("الموضوع مش ليك؟", "قولي إيه اللي يهمك")
        + f'<div style="font-size:14.5px;color:{ib.BODY};">دوس على الزرار واكتب الموضوع في سطر، وهنختار مواضيع الـ Circles الجاية من ردودكم.</div>'
        + f'<div style="padding-top:14px;"><a href="{e(TOPIC_MAIL)}" style="{BTN_OUTLINE}">الموضوع ده مش ليا</a></div>')


def email(first):
    hi = f"أهلاً {first}،" if first else "أهلاً بيك،"
    rows = (
        ib.header("PEAK CIRCLE #4 · TOMORROW")
        + ib.card(f'<div style="font-size:18px;font-weight:800;color:{ib.INK};padding-bottom:6px;">{e(hi)}</div>{e(OPENER)}')
        + guest_card()
        + when_card()
        + topic_card()
        + ib.signature(e(FOOTER))
    )
    return ib.page(e(SUBJECT), e(PRE), rows)


if __name__ == "__main__":
    people = json.load(open(HERE / "people.json"))
    out = HERE / "out"; out.mkdir(exist_ok=True)
    for n, m in enumerate(people, 1):
        (out / f"{n}.html").write_text(email(m["first"]))
    (HERE / "preview.html").write_text(email(people[0]["first"]))

    # campaign files for send_email_campaign: greeting as {{greeting}}, photos as cid:
    MARK = "__G__"
    h = email(MARK).replace(e(f"أهلاً {MARK}،"), "{{greeting}}")
    imgs = re.findall(r'src="data:image/jpeg;base64,[^"]+"', h)
    assert "{{greeting}}" in h and len(imgs) == 2
    h = h.replace(imgs[0], 'src="cid:photo"', 1).replace(imgs[1], 'src="cid:guest"', 1)
    camp = HERE / "campaign"; camp.mkdir(exist_ok=True)
    (camp / "templates.json").write_text(json.dumps({"A": {"subject": SUBJECT, "html": h}}, ensure_ascii=False))
    (camp / "images.json").write_text(json.dumps([
        {"cid": "photo", "filename": "tarek.jpg", "content_base64": base64.b64encode((HERE / "tarek-round.jpg").read_bytes()).decode()},
        {"cid": "guest", "filename": "ragab.jpg", "content_base64": base64.b64encode((HERE / "guest-round.jpg").read_bytes()).decode()}]))
    (camp / "chunk-1.json").write_text(json.dumps([{"email": m["email"], "version": "A",
        "vars": {"greeting": f"أهلاً {m['first']}،" if m["first"] else "أهلاً بيك،"}} for m in people], ensure_ascii=False))
    print(len(people), "built · html", len(h), "chars · no first name:", sum(not m["first"] for m in people))
