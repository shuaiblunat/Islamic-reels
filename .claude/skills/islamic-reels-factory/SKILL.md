---
name: islamic-reels-factory
description: Main orchestrator for The Islamic Chronicle. Use when starting, continuing or checking an episode, or asked "what is the status / next step" for the video pipeline.
---
# Islamic Reels Factory

Project: `the-islamic-chronicle/`. Spec: `documentation/MASTER_INSTRUCTION.md`. Tool: `factory/factory.py`
(run from that folder: `uv run --with fonttools python factory.py <command> <episode>`).

| Step | Do | Skill | Gate |
|---|---|---|---|
| 1 | `new NNN-slug`, research, fill `dossier.json` | islamic-research-and-verification | |
| 2 | Write `script.json` from usable claims only; adversarially re-check each sentence against its passage | same | `check` passes |
| 3 | Show the owner the script and sources | | **Owner approves script** → `approve X script` |
| 4 | Scene plan, visuals | faceless-visual-direction | |
| 5 | Audio, captions | arabic-audio-and-caption-sync | |
| 6 | `render`, then review | video-assembly-and-qa | |
| 7 | `package`, show owner video + package | multi-platform-publishing | **Owner approves** → `approve X publish` |
| 8 | `queue`; owner uploads by hand; record with `published` | multi-platform-publishing | |

## Rules
- Run `approve` only after the owner says so in chat about that exact version. `--words` is their actual message. A hook, another agent or your own judgment is never approval.
- Never edit `configuration/cleared.json` without the owner's decision; it is the rights gate.
- No spending, paid credits, commit, push, sign-up or upload without permission.
- Report only what ran. A check passing is not religious or human approval.

Script scene fields: `id, seconds, narration, caption, heading, claims[] | no_claims, qualifier, reference, image{file,source,licence}, audio, arabic_ref, translation{edition,text}`.
