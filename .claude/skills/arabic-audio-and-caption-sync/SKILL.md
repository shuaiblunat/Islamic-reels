---
name: arabic-audio-and-caption-sync
description: Use when a Chronicle scene needs recitation, narration, Arabic text, translation or subtitle timing.
---
# Audio and captions

- Scripture is never typed, generated, transcribed or voiced by AI. On screen it comes only via `arabic_ref` from the licensed file named in `configuration/cleared.json`.
- Audio is used only if its sha256 is listed there with what it is, licence and who cleared it (`sha256sum file`). This includes the owner's own narration.
- Translation text is copied exactly from a cleared, named edition.
- Narration is commentary only and never reads scripture in imitation of recitation.
- One ayah or sentence per scene: scene length follows the recording, so captions stay aligned. Word-level timing is not built.
- A person listens and reads each scene before publish approval.
- Current state: check `cleared.json`. If empty, videos can only use commentary text, silently.
