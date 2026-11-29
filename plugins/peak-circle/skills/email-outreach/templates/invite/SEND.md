# Send the Circle #4 invite through Peak

Tool: `send_email_campaign` (Peak connector). Peak's own Resend key, sender = the caller's own @yourcompany.com address (Tarek), Reply-To the same.
If ToolSearch "send_email_campaign" finds nothing, stop: the Peak connector in this session has an old tool list.

Files in `campaign/`:
- `templates.json` → `versions` (A, B, C: {subject, html}; greeting = `{{greeting}}`; images `cid:photo`, `cid:guest`)
- `images.json` → `images`
- `chunk-1.json` … `chunk-5.json` → `recipients` (50 / 25 / 50 / 26 / 25 = 176). Chunks 1–2 = A, 3–4 = B, 5 = C.

## 1. Test (now)
One call: `campaign: "circle4-invite"`, `mode: "test"`, `from_name: "Tarek Jamal"`, versions + images as in the files,
recipients = the first person of chunk-1 (A), chunk-3 (B), chunk-5 (C). The tool re-addresses all 3 to Tarek.
Tell Tarek: 3 tests in his inbox, subjects start [TEST A/B/C]. Check: round photos, the guest's navy/gold card, blue button → letspeak.io/circle.

## 2. Full send (only after Tarek says yes)
5 calls, one per chunk, `mode: "send"`, same `campaign: "circle4-invite"`, same versions + images. A repeated call never double-sends.
Report sent / failed per chunk and the total; list failed addresses.

## 3. Log in Peak
- Circle · Email sends (`<database id>`), match_on Name, row "Circle #4 · Invite": Send date 2026-11-23, Sent = count, Send status "Sent", Tarek approved = true.
- Circle · Contacts (`<database id>`), match_on Email, every address sent: Emails received += "Circle #4 invite" (read the row first, keep old values), Last email 2026-11-23, History: prepend `23 Nov · Got the Circle #4 invite (version X)`. Batches of 50.

## 4. Seats
Tarek opens more seats himself when needed. Mention the count once, no warning.
