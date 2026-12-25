---
name: video-assembly-and-qa
description: Use when rendering a Chronicle episode or quality-checking a rendered video before publish approval.
---
# Render and QA

`factory.py render <ep>` builds stills with slow zoom, captions, watermark, audio, end screen, `captions.srt`. It refuses without a current script approval and checks size, length, audio track and caption overflow. Music, sound effects and animated transitions are not built (music undecided, O8).

Then check by looking and listening (extract a frame per scene with ffmpeg):
- [ ] Every sentence matches its claim; disputed points visibly qualified
- [ ] Spelling; names and honorifics; reference shown where needed
- [ ] Arabic correct against the source, diacritics and line breaks
- [ ] No face, figure or unseen-being form; image matches the claim
- [ ] Audio clear, right recording, in sync
- [ ] Text readable, clear of platform buttons; pace allows reading
- [ ] Title and thumbnail claim no more than the video

Report failures and fix them; any change to script or media needs approval again.
