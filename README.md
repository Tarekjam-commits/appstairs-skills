# AppStairs skills

Claude skills from AppStairs that anyone can use. Free, no account needed.

| Kit | What it does |
|---|---|
| `peak-circle` | Run a weekly community session like **Peak Circle**: the invite, last-call and follow-up emails (card templates + copy rules), and 40–60 s clips from each recording (clipping tools, a Remotion video studio, the Circle outro). |

## Install (2 minutes)
Open the Claude desktop app → **Code** tab → new session, and paste:

> Install the AppStairs skills:
> 1. Run `claude plugin marketplace add Tarekjam-commits/appstairs-skills`.
> 2. Run `claude plugin install peak-circle@appstairs-skills`.
> 3. Turn on auto-update for the `appstairs-skills` marketplace.
> 4. Tell me when it's done.

Restart Claude. Then ask, for example: «build the Circle invite» or «clips from my session, the recordings are in Downloads».

**Clips only, once per Mac:** tell Claude «set up session-clipper on my Mac». It installs ffmpeg, whisper, node and the video studio.

## Updates and versions
- Everyone gets the same version. Updates arrive by themselves when Claude restarts; to pull now: «update the appstairs-skills plugins».
- Every change is a new version, listed in [CHANGELOG.md](CHANGELOG.md). Old versions stay in the history and can be restored.
- Don't edit your installed copy: the next update replaces it. Send the correction to the kit's owner instead.

## Licences
Fonts in `kit/studio/public/fonts` are Cairo and Outfit (SIL Open Font License 1.1). Peak and Peak Circle names, the Peak symbol, the Circle sound and outro are AppStairs brand assets: use them only to make Peak Circle content.
