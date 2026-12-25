---
name: multi-platform-publishing
description: Use when preparing titles, descriptions, captions, thumbnails or uploads for YouTube, Instagram, Facebook or Snapchat.
---
# Publishing

Manual upload only. No upload code exists and none is added until the owner asks, using official APIs only. No browser bots or third-party auto-posters.

1. `factory.py package <ep>` → per-platform text, sources.md, captions.srt, thumbnail (16x9).
2. Show the owner the video and package. Only on their yes: `approve <ep> publish`, then `queue <ep>`.
3. Owner uploads from `publishing/queue/<ep>/`, then report the link: `published <ep> <platform> <url>`.
4. Stop all publishing: create `publishing/STOP`.

| Platform | Use | Owner checks at upload |
|---|---|---|
| YouTube | Shorts and documentaries (primary) | audience "made for kids" answer, AI/altered-content question, subtitles file, thumbnail |
| Instagram | Reels | cover, caption, AI label if offered |
| Facebook | Reels on the Page | same |
| Snapchat | Spotlight | at least 30 s to be revenue-eligible |

Length and character limits in the tool are unconfirmed working values. Disclose AI-generated imagery or voice where the platform asks.
