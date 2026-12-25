# Brand Guidelines — DRAFT v0.4

Approved: Concept A, palette with contrast rules, EB Garamond, Source Sans 3 (D33–D35, D37). Provisional: Scheherazade New (D36). The pack as a whole is **draft** until the owner has reviewed all exports (D38).

Rebuild, from `brand/`: `uv run --with fonttools python build_brand.py && node render.js && sh make_clips.sh && python3 check_exports.py` (needs Playwright with Chromium, FFmpeg, Pillow). Edit the scripts, not the exports.

## Logo concepts (brand/logos/concepts/)
| | Concept | Assessment |
|---|---|---|
| **A (approved)** | Heritage Gateway: arch, sun, historic city, open book | Keeps the initial concept's ideas; reads as history and learning; simplifies cleanly |
| B | Eight-point star and book | Common motif in Islamic branding; loses the city |
| C | Arch with "IC" | Very legible; says nothing about history; initials are unknown for a new brand |

A continues the initial concept (brand/logos/reference/) as original flat vector art and drops what fails when small: fine lattice, camels and riders, map. The simplified version removes the city and keeps arch, a half-sun on a horizon and book. A full disc above a book reads as a person's head, so it is not used there.

B and C were not chosen; do not publish them.

## Which file to use
PNG in brand/logos/png, SVG in brand/logos/svg.

| Use | File |
|---|---|
| Primary, any background | primary-emblem_charcoal-bg |
| Transparent emblem on dark / light | primary-emblem_on-dark / _on-light |
| Wide spaces | horizontal_* |
| Tall spaces, end cards | stacked_* |
| Profile pictures, all platforms | circular (Instagram and Snapchat copies in brand/banners) |
| Other small sizes | mark-simple_* |
| One colour | *_mono-ivory, *_mono-charcoal |

Minimum size: emblem 300 px wide; simplified mark 32 px. Clear space: a quarter of the mark's width. Do not stretch, recolour, add effects, or place on busy imagery without the charcoal disc.

## Platform artwork (brand/banners/)
| File | Size | Safe area used |
|---|---|---|
| instagram-profile, snapchat-profile | 1080×1080 | simplified circular mark |
| youtube-banner | 2560×1440 | 1546×423 centre |
| facebook-cover | 1640×624 | 1100×500 centre |
| watermark | 150×150, transparent | — |

Dimensions are standard working values, not confirmed from official help pages (the YouTube page opened on 2026-12-25 did not state them). Check each upload preview.

## Video templates (templates/)
| File | Use |
|---|---|
| intro_{9x16,16x9}.mp4 | 2 s opening, silent, 0.6 s fade-in |
| end-screen_9x16.mp4 / end-screen_16x9.mp4 | 5 s / 8 s ending; the 16:9 middle is left empty for YouTube end-screen elements |
| title-card_*_plate, captions_*_plate | Clean backgrounds to build on |
| *_guide | Layout guides with placeholders. **Never publish** |

9:16 safe zone used: x 60–960, y 180–1600. This is a conservative working value, not confirmed from platform help pages.

Watermark: top-left, inside the safe zone, about 110 px wide on a 1080-wide frame, never over captions.

## Colours (proposed values)
| Name | Hex | Use |
|---|---|---|
| Charcoal | #1F1E1C | Main background, text on light |
| Antique gold | #B08D4A | Ornament, accents, large headings on charcoal |
| Parchment | #EDE0C4 | Light background |
| Earth brown | #6B4A2F | Secondary text on light |
| Ivory | #F7F2E7 | Subtitles and text on dark |

Contrast (calculated): ivory on charcoal 14.9:1, parchment on charcoal 12.7:1, gold on charcoal 5.4:1, brown on parchment 6.1:1. **Gold on parchment (2.4:1) and gold on ivory (2.8:1) fail: never use for text.**

## Typography (proposed, open-licence fonts; verify licence files when added)
Headings: EB Garamond. Subtitles: Source Sans 3. Arabic scripture: Amiri Quran (test against the chosen text; some Qur'an texts need their matching font).

### Subtitles (sample: brand/typography/subtitle-style-sample.png; not scripture)
| Element | Font, size at 1080 wide | Colour | Rules |
|---|---|---|---|
| Arabic scripture | Scheherazade New, 64 px (minimum 56) | Ivory | Right to left, at most 2 lines, never letter-spaced, stretched or animated letter by letter |
| Translation | Source Sans 3, 46 px (minimum 44) | Ivory | Below the Arabic, at most 2 lines at a time |
| Commentary | Source Sans 3, 46 px | Ivory | No gold rules |
| Reference | Source Sans 3, 32 px | Parchment | Under the block |

Scripture and its translation sit between two short gold rules; commentary never does. Over imagery, put text on a charcoal panel at 80% opacity or more. Timing and line breaks are checked by a person.

## Visual rules
No faces, no depiction of Allah or Prophets, no figure or silhouette representing Adam or Hawwa, no invented forms of unseen beings. Per subject: creation — deep indigo, darkness, cosmic texture; Adam — clay, earth, dust, water; divine command — geometry, light and shadow, kinetic calligraphy; jinn — abstract fire textures, no figures. Qur'anic calligraphy is never distorted, broken apart or placed where it is walked on or obscured.

