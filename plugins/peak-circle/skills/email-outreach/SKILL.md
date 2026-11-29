---
name: email-outreach
description: The Peak Circle email workflow, owned by the email owner. Use for every email that goes out from Tarek's address to a list of people — Circle invites, last-call invites, follow-ups to people who came or missed, thank-you emails — and for "email the attendees", "send the Circle emails", "build the invite", "follow-up email", the Monday step of the Circle week card. Builds the list, writes the copy in Tarek's voice, builds one personal email per person, shows a preview, and hands a ready folder to Tarek to send. Never sends on its own.
metadata:
  version: 2026.11.23
  owner: the Circle team
---

# Email outreach (Peak Circle)

Every email goes out **from host@yourcompany.com, one per person, in his name.** the email owner prepares everything; **Tarek approves the preview and presses send.** the email owner prepares; Tarek personalises and sends. Nothing is sent before he has seen every version.

This is the process that sent Circle #2 (67 invites + 43 follow-ups), Circle #3 (111 last-call, 36 follow-ups) with 0 failures. Follow it as is.

## Who does what
| Step | the email owner (with Claude) | Tarek |
|---|---|---|
| 1 Brief | fills the 5 lines below on the Circle week card | — |
| 2 List | builds `people.json` from Peak › Circle · Contacts | pulls new bookings if she can't see them (see step 2) |
| 3 Copy | drafts text in his voice, gets his OK | approves the words |
| 4 Build + preview | builds every email, sends him the preview | approves the look |
| 5 Hand over | attaches the finished email + list + phone screenshots to the week task, sets the send row to "Waiting for Tarek", mentions him | personalises it and sends it himself from his address |
| 6 After | updates both Peak databases: who got what, who came, notes, bounces | — |

## Templates in this skill (pick by email)
| Email | Folder | Start from |
|---|---|---|
| Invite (Monday) | `templates/invite/` | `build.py` (cards: header, guest card, when card, one blue «احجز كرسيك», outline «الموضوع ده مش ليا»), `export_campaign.py` turns the build into Peak send calls, `SEND.md` |
| Last call / reminder (Tuesday) | `templates/last-call/` | `build.py` + `invite_blocks.py` (same cards), reads `people.json` |
| Follow-up (Thursday: came / left early / missed) | `templates/` | `build.py` (the Circle #3/#4 follow-up cards) + `people.example.json` |

Copy the folder into a new working folder per send; never edit the skill's own copy. Swap the speaker photo (`guest-round.jpg` = example) for this week's speaker, round crop, 160 px. Real attendee lists never go in this skill.

## 1. Brief (5 lines on the Circle week card)
1. **Which email**: invite · last call · follow-up (came + missed) · thank-you.
2. **Who**: which groups (came, booked-but-missed, past invitees, Chatter owners, Peak users).
3. **What they get**: topic, date, link, playbook link, promises made live.
4. **Gift**: only if Tarek decided one. Never invent it.
5. **Send day**: words like «إمبارح» / «بكرة» must match the real send day.

## 2. The list → `people.json`
**Everyone lives in Peak › Circle · Contacts** (database `<database id>`), one row per person: Email, First name, Phone, Contact status, Source, Booked, Attended, Times attended, Emails received, Last email, Notes, Gift codes, History. Every send is one row in **Circle · Email sends** (`<database id>`).
- Pull the list with `query_database` on Circle · Contacts (e.g. Attended contains #3, or Emails received does not contain this send). **Always skip** Contact status = Bounced, Opted out, Exclude, No email.
- Write it to `people.json` (shape: `templates/people.example.json`: seat, name, email, first, group, line). `first` comes from First name; `line` from what they said live.
- New people (new bookers) → add a row first, `upsert_database_rows` with `match_on: "Email"`.
- Who booked / who came to the latest Circle lives in the Peak session data. If you can't see it, ask Tarek's Claude (or the Station) to pull it read-only. Never ask for database keys.
- **Always remove**: the team, Tarek, the speaker, test accounts, anyone already emailed for this send, anyone who already booked (for invites).
- **first** = Arabic first name as people say it («دكتور الضيف», «سيف»). No usable name → leave empty, the template writes «أهلاً بيك».
- **line** = one personal line for people who came and said something live. Short, concrete, his voice. Empty is fine.
- Chatter customers: Tarek introduces himself as **«أنا طارق، مؤسس Chatter»**. Check the owner first (some are AppStairs client accounts).

## 3. Copy rules (Tarek's voice — these were all corrections)
- **Short and organised.** One screen. Detail lives in the playbook, not the email. Max 3 numbered blocks, one line and one link each.
- Egyptian Arabic, warm, plain. Cut filler («أنا مبسوط جداً عشانك») and clichés.
- Circle framing = a habit + a growing community: «زي ما متعودين، بنتقابل أونلاين كل أربع في Peak Circle، مجتمع بيكبر من ناس بتحب تتعلم من بعض».
- **Banned words**: «جلسة» (use «session»), «جلسة أونلاين», «أمسية», «أصحاب البيزنس», «وحشتنا» (use «كنا مفتقدينك»), «مكالمة».
- **No bait**: no «أدوات قيمتها 500$», no "free" in a box, no naming Peak as the gift in an invite. Say what they walk away with.
- **No emoji** in subjects or titles. Subject carries the name: «دعوة بكرة لـ Peak Circle: <topic>».
- No "share the link with friends" lines. No "Tarek" sign-off line under a personal reply.
- Arabic + English mixed: an English word followed by a digit flips in RTL. Write «دولار» not "$", add `&rlm;` after an English title, keep digits away from English words.
- Missed email: one-tap reply chips ("what stopped you") as mailto links to Tarek.
- Show Tarek the exact text first. Change the text only on his notes.

## 4. Build + preview
1. Copy `templates/` into a new folder named for the send, e.g. `Circle #5 follow-up`.
2. Edit the top of `build.py`: links (booking, playbook, office), RECAP bullets, PROMISED links, TOPICS, header badge, subjects. Keep the design (cards on grey, black header with his photo). Every email in one series uses the **same design**.
3. Run `python3 build.py` → `out/<seat>.html`, `send-manifest.json`, `preview.html`.
4. Check: every link opens, every first name is right, no «{first}» left, 375px phone width has no sideways scroll.
5. Send Tarek a screenshot of each version (came / missed) + subject lines. Wait for his "correct".

## 5. Hand over to Tarek (he sends, never the email owner)
Tarek sends every Circle email himself, from his own address. the email owner's part ends at a ready package:
- On the week task, attach: the built emails (one `out/` file per person, or one per version), `preview.html`, a phone screenshot of each version, and the list (`people.json` or a CSV: name, email, version, personal line).
- Set the Circle · Email sends row to "Waiting for Tarek" and mention him in a comment: which email, how many people, send day.
- Tarek personalises and fires it from his side (his Claude can use `send_gmail.py` / `send_resend.py` in the folder; they ask for his own password or key and never save it).
- Never send Circle emails yourself, never ask for his password.

## 6. After the send (and after every Circle)
- **Circle · Email sends** row: Sent, Bounced, Replies, Send status = Sent, Lessons (what Tarek corrected this time).
- **Circle · Contacts**, every person who got it (`match_on: "Email"`): add the send to Emails received, set Last email, and add one line at the top of History: `25 Nov · Got the Circle #4 follow-up (came version)`.
- After each Circle: for everyone who came, add the Circle to Attended, update Times attended, add a History line (`25 Nov · Circle #4: came live`) and a Notes line with what they said or asked (`Circle #4: asked about pricing for clinics`). Missed → `Circle #4: booked, did not come`.
- Bounces (arrive in his inbox within the hour) → Contact status = Bounced. Anyone who asks to stop → Opted out.
- Replies (chip replies have subjects like "Peak Circle #3: <reason>") → Replies on the send row + a Notes line on the person.
- Save the send results (the tool's sent / failed list) in the Drive folder.

## Gmail gotchas (already solved in the templates)
- Images only work as inline attachments (`cid:`), never `data:` URLs or links. Rounded corners must be baked into the image.
- Solid colours only (no gradients). System fonts only (Gmail can't load web fonts).
- A plain-text copy goes with every email. 1 email per second. Workspace limit is 2,000/day.
