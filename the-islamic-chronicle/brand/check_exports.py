"""Fail if any brand export is missing, clipped, outside its safe area or the wrong size.
Run after render.js and make_clips.sh: python3 check_exports.py   (needs Pillow, node, ffprobe)"""
import json, pathlib, re, subprocess, tempfile
from PIL import Image

ROOT = pathlib.Path(__file__).parent
T = ROOT / '../templates'
bad = []
def check(ok, msg):
    if not ok: bad.append(msg)

# 1. transparent logo exports: exact set, clear margin, transparent corner
kinds = ['primary-emblem', 'stacked', 'horizontal', 'mark', 'mark-simple']
themes = ['on-dark', 'on-light', 'mono-ivory', 'mono-charcoal']
for k in kinds:
    for t in themes:
        f = ROOT / f'logos/png/{k}_{t}_transparent.png'
        im = Image.open(f); l, u, r, b = im.getchannel('A').getbbox()
        check(min(l, u, im.width - r, im.height - b) >= 1, f'{f.name}: ink touches an edge {(l,u,r,b)} in {im.size}')
        check(im.getpixel((0, 0))[3] == 0, f'{f.name}: corner not transparent')

# 2. sizes
SIZES = {'banners/instagram-profile': (1080,1080), 'banners/snapchat-profile': (1080,1080),
         'banners/youtube-banner_2560x1440': (2560,1440), 'banners/facebook-cover_1640x624': (1640,624),
         'banners/watermark_150_transparent': (150,150), 'logos/png/circular_transparent': (1080,1080)}
for n, s in SIZES.items():
    check(Image.open(ROOT / f'{n}.png').size == s, f'{n}: wrong size')

# 3. safe areas, measured with the background removed
SAFE = {'banners/youtube-banner_2560x1440': (507,508,2053,931), 'banners/facebook-cover_1640x624': (270,62,1370,562)}
TALL = (60, 180, 960, 1600)  # working 9:16 safe zone, not confirmed from platform help pages
for n in ['intro_9x16', 'title-card_9x16_plate', 'title-card_9x16_guide', 'captions_9x16_guide', 'end-screen_9x16']:
    SAFE['../templates/' + n] = TALL
SAFE['../typography-sample'] = TALL
for n in ['intro_16x9', 'title-card_16x9_plate', 'title-card_16x9_guide', 'captions_16x9_guide', 'end-screen_16x9', 'end-screen_16x9_guide']:
    SAFE['../templates/' + n] = (96, 54, 1824, 1026)
with tempfile.TemporaryDirectory() as tmp:
    jobs = []
    for i, n in enumerate(SAFE):
        if n == '../typography-sample': src = ROOT / 'typography/subtitle-style-sample.svg'
        else:
            d, b = n.rsplit('/', 1); src = ROOT / d / 'svg' / f'{b}.svg'
        svg = re.sub(r'<g id="bg">(<rect[^>]*/>)?(<defs><pattern.*?</defs>)?(<rect[^>]*/>)?</g>', '', src.read_text(), count=1)
        w, h = map(int, re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
        p = pathlib.Path(tmp, f'{i}.svg'); p.write_text(svg)
        jobs.append(dict(svg=str(p), png=str(p.with_suffix('.png')), w=w, h=h, name=n))
    (ROOT / 'render-jobs.json').write_text(json.dumps(jobs))
    subprocess.run(['node', str(ROOT / 'render.js')], check=True, capture_output=True)
    for j in jobs:
        ink = Image.open(j['png']).getchannel('A').getbbox(); s = SAFE[j['name']]
        check(ink and ink[0] >= s[0] and ink[1] >= s[1] and ink[2] <= s[2] and ink[3] <= s[3], f"{j['name']}: ink {ink} outside safe {s}")

# 4. profile art stays inside the circular crop
for n in ['logos/png/circular_transparent', 'banners/instagram-profile', 'banners/snapchat-profile']:
    im = Image.open(ROOT / f'{n}.png').convert('RGB'); px = im.load(); bg = px[0, 0] if 'banners' in n else None
    if bg:
        check(all(max(abs(a - b) for a, b in zip(px[x, y], bg)) <= 3 for x in range(0,1080,3) for y in range(0,1080,3) if (x-540)**2 + (y-540)**2 > 541**2),
              f'{n}: artwork outside circle')

# 5. clips
for n, w, h, d in [('intro_9x16',1080,1920,2), ('intro_16x9',1920,1080,2), ('end-screen_9x16',1080,1920,5), ('end-screen_16x9',1920,1080,8)]:
    out = subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height,r_frame_rate:format=duration','-of','csv=p=0',str(T/f'{n}.mp4')],
                         capture_output=True, text=True, check=True).stdout.split()
    check(out[0] == f'{w},{h},30/1' and float(out[1]) == d, f'{n}.mp4: {out}')
    check((T/f'{n}.mp4').stat().st_mtime >= (T/f'{n}.png').stat().st_mtime, f'{n}.mp4: older than its frame, run make_clips.sh')

print('\n'.join(bad) or 'all export checks passed')
raise SystemExit(bool(bad))
