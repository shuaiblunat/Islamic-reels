# The Islamic Chronicle — Project Master

*"Discovering Islamic history, one story at a time."*

Full specification (authoritative): [documentation/MASTER_INSTRUCTION.md](documentation/MASTER_INSTRUCTION.md)

## Mission
Source-referenced, faceless educational videos presenting Islamic history chronologically, from the earliest events described in Islamic sources.

## Current phase
Operations (D42). Plan: EXECUTION_PLAN.md; accounts: ACCOUNT_SETUP.md. Last updated 2026-12-25.

## Status
| Item | Status |
|---|---|
| Folder structure and management documents | IMPLEMENTED |
| Brand pack | IMPLEMENTED, DRAFT: direction approved (D33); exports await owner review |
| Arabic font check | IMPLEMENTED (coverage and shaping tested; scripture not yet rendered) |
| Brand email and accounts | NOT STARTED (owner) |
| Recitation and translation rights | BLOCKED (written confirmation needed) |
| Claude Code skills and orchestrator | IMPLEMENTED (6); confirmed to load in a session; not yet tested on a real episode |
| Research records | IMPLEMENTED as per-episode dossier.json with checks (no SQL database) |
| Production engine | VERIFIED on placeholder content only (factory/test_factory.py) |
| Publishing | Packages and manual queue IMPLEMENTED; no API, nothing connected |
| Episodes | NOT STARTED (folders only) |

## Documents
[Decisions](DECISION_REGISTER.md) · [Roadmap](ROADMAP.md) · [Open decisions](OPEN_DECISIONS.md) · [Architecture](TECHNICAL_ARCHITECTURE.md) · [Research standards](RESEARCH_STANDARDS.md) · [Brand](BRAND_GUIDELINES.md) · [Licences](LICENCE_REGISTER.md) · [Costs](COST_REGISTER.md) · [Pilot review](PILOT_REVIEW.md)

## Status terms
PLANNED (designed, not built) · IN PROGRESS · IMPLEMENTED (exists) · VERIFIED (exists and checked by a real test) · BLOCKED · OWNER DECISION REQUIRED · NOT STARTED
