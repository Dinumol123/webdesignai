---
name: update-project-hub
description: Check the Mewije Music Academy project's real state (tests, development server, live website, database counts, Git commits or recent file changes, card progress) and update and republish the owner's "Mewije Project Hub" artifact board. Use this whenever the owner asks about progress, status, the board, the hub or "where are we". ALSO use it proactively, without being asked, at the end of any turn in which project work moved forward, for example a feature was built, fixed or tested, the owner approved or decided something, the owner supplied content (logo, photos, facts), the owner finished a step (e.g. created their login), or a phase started or finished.
---

# Update the Mewije Project Hub

The hub is the owner's progress board, published as the artifact **"Mewije Project Hub"**.

| What | Where |
|---|---|
| Artifact slug | `9e22a688-6460-42d6-8b9d-6484269ba212` |
| Page (layout + fixed reference sections) | `docs/hub/index.html` (served as `index.html`) |
| Data (cards, phases, status, health) | `docs/hub/data.json` (served as `data.json`; the page fetches it) |
| Checker | `.claude/skills/update-project-hub/scripts/collect_status.py` |
| Source of truth for requirements | `docs/PRD.md`, `docs/DISCOVERY_NOTES.md`, `CLAUDE.md` |

The owner is non-technical. Everything written into the hub must be plain, short and friendly.

## Steps

### 1. Collect the real state (always)
From the project root:
```powershell
.\.venv\Scripts\python.exe .claude\skills\update-project-hub\scripts\collect_status.py
```
- It runs the tests, checks `http://127.0.0.1:5000`, reads **counts only** from the database, reads Git commits (or recently changed files if Git is absent), checks the live site if `environments.production.url` is set, applies every card's `auto` rule, and writes `docs/hub/data.json`.
- Add `--no-tests` only if the tests were run in this same turn and nothing changed since. Use `--dry-run` to preview without writing.
- Read the printed JSON report: `auto_card_changes`, `tests`, `dev_server`, `production`, `stats`.
- **If tests fail:** do not mark anything done that depends on the failing area. Set the related card to `dev`, and tell the owner plainly that Claude is fixing it.

### 2. Judge the cards that have no `auto` rule
Open `docs/hub/data.json` and move cards based on **evidence** from this session, the code, `docs/DISCOVERY_NOTES.md` and `docs/PRD.md`:

| Status | Use when | Evidence needed |
|---|---|---|
| `plan` | Agreed but not started | In PRD/roadmap |
| `dev` | Claude is building or fixing it right now | Code being written this session, or failing tests |
| `test` | Built and passing tests; **the owner** should try it | Tests pass + owner has not confirmed |
| `wait` | Blocked on something only the owner can give (content, decision, account) | Listed in PRD §17 or asked in chat |
| `done` | Finished | Internal work: built + tests pass + checked running. Owner-facing work: the owner confirmed, or the checker proves it (auto rule) |

Rules:
- **Never mark `done` without evidence.** If unsure, leave it unchanged and mention it in your reply.
- Never move a card backwards unless evidence shows it regressed (e.g. failing tests), and say why.
- **New work** (a feature, change request, fix or owner task not on the board): add a card with a unique kebab-case `id`, `t` (title, 2 to 6 words), `s`, `p` (phase 1 to 9, see `phases`), `who` (`You`, `Claude` or `You + Claude`), and `d` (one plain sentence). Add an `auto` rule if a database count or check can prove completion. Supported: `{"when": "<signal><op><int>", "then": "<status>", "else": "<status>|keep"}`; signals are the integer keys in `stats` plus `tests_failed`, `dev_up` and `production_up`.
- **Inputs table** (`inputs`): keep in step with PRD §17. Link each item to its card via `card` (the page shows "Received" when that card is done).
- **Production:** when the site goes live, set `environments.production.url` to the real address, so later runs check it automatically.
- **Summary:** rewrite `summary` in one or two sentences: where the project stands and what the next step is.
- **Change log:** add one entry at the top of `changes` for each meaningful change in this turn (`{"date": "YYYY-MM-DD", "text": "…"}`, plain language). Keep at most 30 entries.

### 3. Keep the fixed sections in step (only if facts changed)
`docs/hub/index.html` holds reference sections written in the page: Overview, Courses table, Screens, Features, Business rules, Tests list, Decisions and Technology. If this turn changed any of those facts (a new screen, a new business rule, new tests, a new owner decision), edit that section so it matches `docs/PRD.md`. Do not restyle the page.

### 4. Validate
```powershell
.\.venv\Scripts\python.exe -c "import json;d=json.load(open('docs/hub/data.json',encoding='utf-8'));ids=[c['id'] for c in d['cards']];assert len(ids)==len(set(ids)),'duplicate card id';assert all(c['s'] in {'plan','dev','test','wait','done'} for c in d['cards']);assert all(any(p['id']==c['p'] for p in d['phases']) for c in d['cards']);print('ok',len(ids),'cards')"
```

### 5. Republish the artifact
1. `get_artifact` with the slug → note `version` (base_version) and `read`.
2. `publish_files` with `slug`, `base_version`, and `files`:
   - `{"as": "data.json", "path": "<abs path>\\docs\\hub\\data.json"}` (always)
   - `{"as": "index.html", "path": "<abs path>\\docs\\hub\\index.html"}` (only if step 3 changed it)
   - Pass `shared_live` with the `read` value if it is `users`, `org` or `public`. Omit `title` and `icon`.
3. On a version conflict, run `get_artifact` again and retry with the new version (the files on disk are the truth).

### 6. Tell the owner (short, plain language)
- What moved on the board (e.g. "Create your login → Completed").
- Test result and whether the website is running.
- The next one or two things, and who does them.
- The hub link: https://claude.ai/artifact/LXabSM8Buaj2Trp5i5U2do

When run proactively at the end of other work, keep this to two or three lines.

## Never
- Never put personal data in the hub: no enquiry names, phones or emails, no passwords or keys, nothing from `.env`. Counts only.
- **Never put teacher names in the hub** (the owner's rule; the hub may be shared).
- Never invent progress, dates, test results or facts about the institute.
- This skill does not change the website's code. If the checker shows a problem, report it and fix it as separate work.
