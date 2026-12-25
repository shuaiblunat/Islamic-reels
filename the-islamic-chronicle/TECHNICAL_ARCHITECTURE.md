# Technical Architecture — Islamic History Reels Factory (PLANNED)

## Environment (inspected 2026-12-25, this cloud container)
Ubuntu 24.04 · 4 CPUs · 15 GB RAM · ~60 GB free · Python 3.13 · Node 22 · FFmpeg 6.1 · Pillow · Playwright/Chromium · git, gh, uv. No `sqlite3` command (Python's built-in module works). No system Arabic fonts (project copies in brand/typography/fonts/). The container is temporary: only committed and pushed files persist.

## Design
One Python package with a command-line entry point, SQLite for records, Remotion (TypeScript) for composition, FFmpeg for audio and export. No server, queue system or web interface until a real need appears.

| Module (spec 7.2) | Starts as | Phase |
|---|---|---|
| source_manager, evidence_manager, research_engine | SQLite tables + functions; research done with Claude, checked by a person | 5 |
| script_engine, scene_generator | Structured files per episode (claims referenced by ID) | 6 |
| illustration_engine, animation_engine, narration_engine | Provider interface with a manual "drop file in folder" provider first | 6 |
| audio_manager, subtitle_engine | Import, checksum, timing file, SRT/ASS export | 6 |
| video_renderer | Remotion composition, FFmpeg finishing | 6 |
| quality_control | Automated technical checks + a human checklist | 6 |
| publishing_manager, scheduler, analytics_engine | Queue table, STOP flag, export packages; APIs later | 8 |
| configuration_manager | One config file; secrets from environment variables only | 4 |

A provider interface is added when a module has a real provider, not before.

## Data flow
episode → sources → claims → draft script → **script approval** → storyboard → assets + licensed audio → captions → render → QA → **publishing approval** → platform packages → publish → results → analytics.

Each stage records pass or fail; the next stage refuses to run without a pass. Approvals store who, when and a hash of exactly what was approved, so any later change voids them.

## Arabic rendering
Text comes unchanged from a licensed source file, never retyped or generated. Render through Chromium (Remotion) for correct shaping and right-to-left order, with a bundled OFL font. Compare a checksum of displayed text with the source; a person checks rendered frames for diacritics and line breaks.

### Font findings (2026-12-25)
Coverage of 87 Arabic letters and marks (U+0621–065F, 0670–0671, 06D6–06ED, 08F0–08F2): Scheherazade New, Amiri and Noto Naskh Arabic 87/87; Amiri Quran 81/87 (lacks U+0659–065B and 065D–065F, which the chosen text may or may not use). All four shaped a vowelled, non-scriptural sample correctly in Chromium. Coverage does not prove correct mark placement.

`brand/typography/check_arabic.py` refuses text with any character that is not Arabic or lacks a glyph in the chosen font, including Latin punctuation, presentation forms and direction marks. The renderer must call it before drawing.

Still to do when a licensed text exists: run the check over every ayah used; render ayahs with stacked marks; a person compares frames with a printed mushaf. The King Fahd Complex (KFGQPC) fonts were not assessed; their licence must be read first.

## Alignment
Use supplied ayah/word timing where licensed; otherwise set timing by hand. No automatic transcription of scripture.

## Publishing (to confirm from official documentation in Phase 8; not verified now)
YouTube Data API v3 (quota; unaudited projects may be limited to private uploads) · Meta Graph API (professional account, linked Page, app review) · Snapchat: manual package.

## Security
No credentials in the repository; `.gitignore` excludes `.env` and token files. OAuth for platforms.

## Dependencies
Brand build: fontTools (run through `uv`, not installed into the project), Playwright/Chromium, FFmpeg. Candidates later: Remotion; an image provider (paid, needs approval).

## Existing tools worth reusing
Skills already available in this Claude session: islamic-research-scholar, islamic-multilingual-translation, islamic-bayaan-master, ig-reel. Connectors: quran_ai (text, translations, tafsir lookup), Source Library (historical books), image/video generation (Higgsfield, credit-based — needs approval). Project skills should call or reference these, not duplicate them. They have not been assessed in detail.
