"""Builds every brand SVG. Run: uv run --with fonttools python build_brand.py && node render.js"""
import base64, json, pathlib, shutil, sys
sys.dont_write_bytecode = True
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

ROOT = pathlib.Path(__file__).parent
CH, GOLD, PARCH, BROWN, IVORY = '#1F1E1C', '#B08D4A', '#EDE0C4', '#6B4A2F', '#F7F2E7'
SERIF, SANS = 'EBGaramond.ttf', 'SourceSans3.ttf'
_fonts, jobs = {}, []

def text(s, size, x, y, fill, font=SERIF, wght=600, track=0.0, anchor='middle'):
    f = _fonts.setdefault(font, TTFont(ROOT / 'typography/fonts' / font))
    gs, cmap, k = f.getGlyphSet(location={'wght': wght}), f.getBestCmap(), size / f['head'].unitsPerEm
    out, adv = [], 0.0
    for c in s:
        g = gs[cmap[ord(c)]]  # KeyError = glyph missing: fail, never substitute
        pen = SVGPathPen(gs); g.draw(pen)
        out.append(f'<path transform="translate({adv:.2f} 0) scale({k} {-k})" d="{pen.getCommands()}"/>')
        adv += g.width * k + track * size
    adv -= track * size
    x0 = x - {'middle': adv / 2, 'start': 0, 'end': adv}[anchor]
    return f'<g fill="{fill}" transform="translate({x0:.2f} {y})">{"".join(out)}</g>'

# ---- mark, drawn in a 1000x1000 box; no people, animals or figures ----
ARCH = 'M165 900V470C165 300 395 265 500 75C605 265 835 300 835 470V900'
INNER = 'M222 640V475C222 345 405 300 500 160C595 300 778 345 778 475V640'
BOOK = 'M500 735C420 665 290 660 195 700V865C290 828 420 835 500 900C580 835 710 828 805 865V700C710 660 580 665 500 735Z'
LINES = ('M500 735V900M245 735C320 712 400 718 455 750M245 775C320 752 400 758 455 790'
         'M755 735C680 712 600 718 545 750M755 775C680 752 600 758 545 790')
def crenel(x, y, w, h):
    t = w / 5
    return f'M{x} {y+h}V{y}h{t}v{t}h{t}v{-t}h{t}v{t}h{t}v{-t}h{t}V{y+h}Z'
CITY = ''.join(crenel(*a) for a in [(265,570,80,90),(345,530,65,130),(410,590,70,70),(480,500,85,160),
                                    (565,560,60,100),(625,465,75,195),(700,575,55,85)])
_n = 0
def mark(arch, sun, city, book, level='full'):
    """level: full (city), simple (sun + book, for small sizes)"""
    global _n; _n += 1; m = f'm{_n}'
    cut = f'<path d="{CITY}" fill="#000" stroke="#000" stroke-width="22"/>' if level == 'full' else ''
    mask = lambda i, body: (f'<mask id="{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000">'
                            f'<rect width="1000" height="1000" fill="#fff"/>{body}</mask>')
    heavy = 58 if level == 'simple' else 40
    s = '<defs>' + mask(m+'s', cut) + mask(m+'b', f'<path d="{LINES}" fill="none" stroke="#000" stroke-width="{14 if level=="full" else 24}" stroke-linecap="round"/>') + '</defs>'
    s += f'<path d="{ARCH}" fill="none" stroke="{arch}" stroke-width="{heavy}" stroke-linejoin="miter"/>'
    if level == 'full':
        s += f'<path d="{INNER}" fill="none" stroke="{arch}" stroke-width="10"/>'
        s += f'<circle cx="500" cy="440" r="105" fill="{sun}" mask="url(#{m}s)"/><path d="{CITY}" fill="{city}"/>'
    else:
        # a risen half-sun on a horizon, never a full disc: a dot above a book reads as a person's head
        s += f'<path d="M335 590a165 165 0 0 1 330 0Z" fill="{sun}"/><rect x="250" y="622" width="500" height="34" fill="{sun}"/>'
    fit = 'translate(50 80) scale(.9)' if level == 'simple' else ''  # clear the heavier arch
    return s + f'<g transform="{fit}"><path d="{BOOK}" fill="{book}" mask="url(#{m}b)"/></g>'

def place(inner, x, y, size, box=1000):
    return f'<g transform="translate({x} {y}) scale({size/box})">{inner}</g>'

THEMES = {  # arch, sun, city, book, word1, word2
    'on-dark':    (GOLD, GOLD, IVORY, PARCH, IVORY, GOLD),
    'on-light':   (CH, BROWN, CH, BROWN, CH, BROWN),
    'mono-ivory': (IVORY,)*6, 'mono-charcoal': (CH,)*6}

def words(cx, top, w1, w2, scale=1.0, rules=True):
    """THE / ISLAMIC / CHRONICLE block; returns svg, height 330*scale"""
    s = text('THE', 62*scale, cx, top+55*scale, w1, track=.12)
    if rules:
        for a, b in [(-300,-110), (110,300)]:
            s += f'<rect x="{cx+a*scale}" y="{top+33*scale}" width="{(b-a)*scale}" height="{4*scale}" fill="{w2}"/>'
    s += text('ISLAMIC', 190*scale, cx, top+215*scale, w1, track=.02)
    return s + text('CHRONICLE', 112*scale, cx, top+325*scale, w2, track=.06)

def svg(path, w, h, body, bg=None, pattern=False, png=None):
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    if pattern:
        b += ('<defs><pattern id="p" width="120" height="120" patternUnits="userSpaceOnUse">'
              f'<g fill="none" stroke="{GOLD}" stroke-width="1.5" opacity=".13"><rect x="30" y="30" width="60" height="60"/>'
              '<rect x="30" y="30" width="60" height="60" transform="rotate(45 60 60)"/><path d="M0 60H18M102 60H120M60 0V18M60 102V120"/></g></pattern></defs>'
              f'<rect width="{w}" height="{h}" fill="url(#p)"/>')
    p = ROOT / path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g id="bg">{b}</g>{body}</svg>')
    if png: jobs.append({'svg': str(p), 'png': str(ROOT / png), 'w': w, 'h': h})

def emblem(t):  # primary logo
    a, s, c, bk, w1, w2 = t
    return (f'<circle cx="800" cy="800" r="772" fill="none" stroke="{a}" stroke-width="16"/>'
            f'<circle cx="800" cy="800" r="735" fill="none" stroke="{a}" stroke-width="4"/>'
            + place(mark(a, s, c, bk), 395, 125, 810) + words(800, 920, w1, w2, 1.1)
            + f'<path d="M800 1340l26 26-26 26-26-26Z" fill="{w2}"/><rect x="560" y="1364" width="190" height="4" fill="{w2}"/><rect x="850" y="1364" width="190" height="4" fill="{w2}"/>')
def stacked(t):
    return place(mark(*t[:4]), 100, 0, 800) + words(500, 800, t[4], t[5], 1.0)
HW = 1255  # true lockup width: 62 margin + ink to 1193; text is centred at 800
def horizontal(t):
    return place(mark(*t[:4]), 0, 0, 430) + words(800, 50, t[4], t[5], 1.0)
def disc(t, level='simple'):
    return (f'<circle cx="540" cy="540" r="540" fill="{CH}"/><circle cx="540" cy="540" r="500" fill="none" stroke="{GOLD}" stroke-width="18"/>'
            + place(mark(*t[:4], level=level), 160, 148, 760))

shutil.rmtree(ROOT / 'logos/svg', ignore_errors=True)
dark = THEMES['on-dark']
for name, t in THEMES.items():
    for kind, w, h, fn in [('primary-emblem',1600,1600,emblem), ('stacked',1000,1150,stacked), ('horizontal',HW,430,horizontal)]:
        svg(f'logos/svg/{kind}_{name}.svg', w, h, fn(t), png=f'logos/png/{kind}_{name}_transparent.png')
    svg(f'logos/svg/mark_{name}.svg', 1000, 1000, mark(*t[:4]), png=f'logos/png/mark_{name}_transparent.png')
    svg(f'logos/svg/mark-simple_{name}.svg', 1000, 1000, mark(*t[:4], level='simple'), png=f'logos/png/mark-simple_{name}_transparent.png')
svg('logos/svg/primary-emblem_charcoal-bg.svg', 1600, 1600, emblem(dark), bg=CH, png='logos/png/primary-emblem_charcoal-bg.png')
svg('logos/svg/circular.svg', 1080, 1080, disc(dark), png='logos/png/circular_transparent.png')

# ---- platform artwork ----
B = 'banners/'
def art(n, w, h, body, pattern=True):
    svg(f'{B}svg/{n}.svg', w, h, body, bg=CH, pattern=pattern, png=f'{B}{n}.png')
for n in ('instagram-profile', 'snapchat-profile'):
    art(n, 1080, 1080, disc(dark), pattern=False)
TAG = 'Discovering Islamic history, one story at a time.'
def lockup_tag(cx, top, width):
    s = width/1120
    return (place(horizontal(dark), cx-HW*s/2, top, width, box=1120)
            + text(TAG, 52*s, cx, top+500*s, PARCH, font=SANS, wght=400))
art('youtube-banner_2560x1440', 2560, 1440, lockup_tag(1280, 515, 880))
art('facebook-cover_1640x624', 1640, 624, lockup_tag(820, 135, 820))
svg(f'{B}svg/watermark.svg', 150, 150, f'<circle cx="75" cy="75" r="74" fill="{CH}" opacity=".72"/>'
    + place(mark(IVORY, GOLD, IVORY, IVORY, level='simple'), 17, 15, 116), png=f'{B}watermark_150_transparent.png')

# ---- concepts for comparison ----
def star(cx, cy, r, c):
    sq = f'<rect x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" fill="none" stroke="{c}" stroke-width="26"'
    return sq + '/>' + sq + f' transform="rotate(45 {cx} {cy})"/>'
ca = mark(*dark[:4])
cb = star(500,500,320,GOLD) + place(f'<path d="{BOOK}" fill="{PARCH}"/><path d="{LINES}" fill="none" stroke="{CH}" stroke-width="16"/>', 160, -40, 680)
cc = f'<path d="{ARCH}" fill="none" stroke="{GOLD}" stroke-width="44"/>' + text('IC', 390, 500, 750, IVORY)
for n, body in [('A-heritage-gateway', ca), ('B-geometric-star', cb), ('C-arch-monogram', cc)]:
    svg(f'logos/concepts/concept-{n}.svg', 1000, 1000, body, bg=CH, png=f'logos/concepts/concept-{n}.png')

# ---- static templates and intro/end frames (top-level templates/) ----
T = '../templates/'
def tpl(n, w, h, body): svg(f'{T}svg/{n}.svg', w, h, body, bg=CH, pattern=True, png=f'{T}{n}.png')
def box(x, y, w, h, label, size=36):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{CH}" stroke="{GOLD}" stroke-width="3" stroke-dasharray="14 10"/>'
            + text(label, size, x+w/2, y+h/2+size*.33, PARCH, font=SANS, wght=400))
for r, w, h in [('9x16',1080,1920), ('16x9',1920,1080)]:
    cx = w/2; tall = h > w
    x, bw = (64, 892) if tall else (240, 1440)  # 9:16 keeps clear of the right-hand app buttons
    tpl(f'intro_{r}', w, h, place(stacked(dark), cx-(300 if tall else 270), 480 if tall else 190, 600 if tall else 540))
    head = place(mark(*dark[:4], level='simple'), cx-90, 300 if tall else 100, 180)
    tpl(f'title-card_{r}_plate', w, h, head)
    tpl(f'title-card_{r}_guide', w, h, head + box(94 if tall else 260, 640 if tall else 340, 860 if tall else 1400, 420, 'EPISODE TITLE', 64)
        + text('EPISODE 000', 44, cx, 1180 if tall else 860, GOLD, track=.15))
    tpl(f'captions_{r}_plate', w, h, '')
    tpl(f'captions_{r}_guide', w, h, box(x, 200 if tall else 80, bw, 860 if tall else 560, 'VISUAL AREA')
        + box(x, 1100 if tall else 670, bw, 210 if tall else 170, 'ARABIC SCRIPTURE (above)')
        + box(x, 1340 if tall else 860, bw, 180 if tall else 110, 'English translation (below)')
        + text('Source reference', 32, x+bw/2, 1575 if tall else 1020, GOLD, font=SANS, wght=400))
NOTE = 'Sources are listed with this video'
tpl('end-screen_9x16', 1080, 1920, place(stacked(dark), 290, 360, 500)
    + text(NOTE, 40, 540, 1160, PARCH, font=SANS, wght=400)
    + text('Follow for the next chapter', 56, 540, 1270, IVORY))
end = (place(horizontal(dark), 960-HW*(800/1120)/2, 90, 800, box=1120)
       + text(NOTE, 34, 960, 990, PARCH, font=SANS, wght=400))
tpl('end-screen_16x9', 1920, 1080, end)  # the space in the middle is for YouTube end-screen elements
tpl('end-screen_16x9_guide', 1920, 1080, end + box(150, 520, 711, 400, 'YouTube video element') + box(1059, 520, 711, 400, 'YouTube video element'))

# ---- subtitle style sample: ordinary vowelled Arabic, deliberately NOT scripture ----
sys.path.insert(0, str(ROOT / 'typography'))
from check_arabic import missing
AR = 'التَّارِيخُ الإِسْلَامِيُّ قِصَّةٌ تِلْوَ قِصَّةٍ'
assert not missing(AR, 'ScheherazadeNew-Regular.ttf')
def face(name, file):
    data = base64.b64encode((ROOT / 'typography/fonts' / file).read_bytes()).decode()
    return f"@font-face{{font-family:'{name}';src:url(data:font/ttf;base64,{data})}}"
def line(t, y, size, fill, fam, extra=''):
    return f'<text x="510" y="{y}" text-anchor="middle" font-family="{fam}" font-size="{size}" fill="{fill}" {extra}>{t}</text>'
rule = lambda y: f'<rect x="360" y="{y}" width="300" height="3" fill="{GOLD}"/>'
svg('typography/subtitle-style-sample.svg', 1080, 1920,
    f'<style>{face("AR", "ScheherazadeNew-Regular.ttf")}{face("EN", "SourceSans3.ttf")}</style>'
    + line('SAMPLE LAYOUT — NOT SCRIPTURE', 420, 34, GOLD, 'EN')
    + line('Commentary: plain text, no rules', 640, 46, IVORY, 'EN')
    + rule(1060) + line(AR, 1190, 64, IVORY, 'AR', 'direction="rtl" xml:lang="ar"')
    + line('Translation line sits here, below the Arabic,', 1330, 46, IVORY, 'EN')
    + line('on no more than two lines.', 1390, 46, IVORY, 'EN')
    + rule(1450) + line('Source reference', 1530, 32, PARCH, 'EN'),
    bg=CH, png='typography/subtitle-style-sample.png')
(ROOT / 'render-jobs.json').write_text(json.dumps(jobs))
print(len(jobs), 'renders')
