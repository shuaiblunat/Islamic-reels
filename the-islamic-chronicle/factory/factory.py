#!/usr/bin/env python3
"""The Islamic Chronicle pipeline: check -> approve script -> render -> package -> approve publish -> queue.
Nothing here uploads anything. Run: uv run --with fonttools python factory.py <command> <episode> ...
Limits: claims are linked per scene, not per sentence; visuals and religious accuracy need a human;
`approve` records who said what, it is not a security control."""
import argparse, base64, datetime, hashlib, html, json, os, pathlib, re, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
BRAND = HERE.parent / 'brand'
ROOT = pathlib.Path(os.environ.get('CHRONICLE_ROOT') or HERE.parent)

CATEGORY_SOURCE = {'Q': 'quran', 'H': 'hadith', 'T': 'tafsir', 'S': 'scholarship', 'R': 'history', 'D': None, 'U': None}
STATUSES = ['UNRESEARCHED', 'RESEARCH IN PROGRESS', 'SOURCE IDENTIFIED', 'SOURCE CHECKED', 'CLAIM VERIFIED',
            'DISPUTED', 'UNRESOLVED', 'EXCLUDED', 'EDITORIAL APPROVED']
USABLE = {'CLAIM VERIFIED', 'DISPUTED', 'EDITORIAL APPROVED'}
FRAME = {'9x16': (1080, 1920, (60, 180, 960, 1600)), '16x9': (1920, 1080, (96, 54, 1824, 1026))}
HONORIFICS = ['عليه السلام', 'عليها السلام', 'عليهم السلام', 'رضي الله عنه', 'رضي الله عنها', 'سبحانه وتعالى', 'ﷺ', 'ﷻ']
ARABIC = re.compile('[\u0600-\u06ff\u0750-\u077f\u0870-\u08ff\ufb50-\ufdff\ufe70-\ufeff]')

class Refused(Exception):
    pass

def load(p, default=None):
    p = pathlib.Path(p)
    if not p.exists():
        if default is not None:
            return default
        raise Refused(f'missing file: {p}')
    return json.loads(p.read_text())

def sha(*paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(pathlib.Path(p).name.encode() + b'\0' + hashlib.sha256(pathlib.Path(p).read_bytes()).digest())
    return h.hexdigest()

def inside(ep, rel):
    p = (ep / rel).resolve()
    if not p.is_relative_to(ep.resolve()) or not p.is_file():
        raise Refused(f'file must exist inside the episode folder: {rel}')
    return p

def cleared():
    return load(ROOT / 'configuration/cleared.json')

def filled(d, *keys):
    return all(isinstance(d.get(k), str) and d[k].strip() for k in keys)

# ---------- evidence ----------
def check_dossier(d):
    errors, claims = [], {}
    for c in d.get('claims', []):
        cid = c.get('id')
        if not filled(c, 'id', 'text') or cid in claims:
            errors.append(f'claim needs a unique id and text: {cid}'); continue
        claims[cid] = c
        cat, status, sources = c.get('category'), c.get('status'), c.get('sources', [])
        if cat not in CATEGORY_SOURCE or status not in STATUSES:
            errors.append(f'{cid}: unknown category {cat!r} or status {status!r}'); continue
        if status not in USABLE:
            continue
        if cat == 'U':
            errors.append(f'{cid}: unsupported popular claims can never be marked {status}')
        good = [s for s in sources if filled(s, 'ref', 'url', 'retrieved', 'passage', 'checked_by')
                and s['url'].startswith('https://') and re.fullmatch(r'\d{4}-\d\d-\d\d', s['retrieved'])]
        if not good or len(good) != len(sources):
            errors.append(f'{cid}: every source needs ref, https url, retrieved date, passage read and checked_by')
        need = CATEGORY_SOURCE.get(cat)
        if need and not any(s.get('type') == need for s in good):
            errors.append(f'{cid}: category {cat} needs a checked {need} source')
        for s in good:
            if s.get('type') == 'quran':
                m = re.fullmatch(r'(\d{1,3}):(\d{1,3})(-\d{1,3})?', s['ref'])
                if not m or not (1 <= int(m[1]) <= 114 and 1 <= int(m[2]) <= 286):
                    errors.append(f'{cid}: Qur\'an ref must look like 2:30')
            if s.get('type') == 'hadith' and not filled(s, 'collection', 'number', 'grading', 'grading_authority'):
                errors.append(f'{cid}: hadith needs collection, number, grading, grading_authority')
            elif s.get('type') == 'hadith' and cat == 'H' and s['grading'].strip().lower() not in ('sahih', 'hasan'):
                errors.append(f'{cid}: category H needs grading sahih or hasan; otherwise use D with a qualifier')
    return errors, claims

def check(ep):
    """Return (errors, script, claims)."""
    errors, claims = check_dossier(load(ep / 'dossier.json'))
    s, ok = load(ep / 'script.json'), cleared()
    if s.get('format') not in FRAME:
        errors.append("format must be '9x16' or '16x9'")
    if not filled(s, 'title', 'description') or len(s.get('title', '')) > 100:
        errors.append('title (max 100 characters) and description are required')
    scenes = s.get('scenes') or []
    if not scenes:
        errors.append('script has no scenes')
    texts = [('title', s.get('title', '')), ('description', s.get('description', ''))]
    seen = set()
    for sc in scenes:
        sid = str(sc.get('id', ''))
        if not re.fullmatch(r'[A-Za-z0-9_-]+', sid) or sid in seen:
            errors.append(f'scene ids must be unique and simple: {sid!r}')
        seen.add(sid)
        if not isinstance(sc.get('seconds'), (int, float)) or not 1 <= sc['seconds'] <= 60:
            errors.append(f'{sid}: seconds must be 1 to 60')
        ids = sc.get('claims') or []
        if not ids and not filled(sc, 'no_claims'):
            errors.append(f'{sid}: list the claims it rests on, or give no_claims with a reason')
        for i in ids:
            c = claims.get(i)
            if not c:
                errors.append(f'{sid}: unknown claim {i}')
            elif c.get('status') not in USABLE:
                errors.append(f"{sid}: claim {i} is {c.get('status')} and cannot be used")
            elif (c['status'] == 'DISPUTED' or c.get('category') == 'D') and not filled(sc, 'qualifier'):
                errors.append(f'{sid}: claim {i} is disputed; the scene needs an on-screen qualifier')
        texts += [(f'{sid}.{k}', str(sc.get(k, ''))) for k in ('narration', 'caption', 'qualifier', 'reference')]
        try:
            if 'image' in sc:
                if not filled(sc['image'], 'file', 'source', 'licence'):
                    raise Refused('image needs file, source and licence')
                inside(ep, sc['image']['file'])
            if 'audio' in sc and sha_file(inside(ep, sc['audio'])) not in ok['audio']:
                raise Refused('audio is not in configuration/cleared.json (rights not recorded)')
            if 'translation' in sc:
                if not filled(sc['translation'], 'edition', 'text') or sc['translation']['edition'] not in ok['translations']:
                    raise Refused('translation edition is not cleared')
                texts.append((f'{sid}.translation', sc['translation']['text']))
            if 'arabic_ref' in sc:
                arabic(sc['arabic_ref'])
        except Refused as e:
            errors.append(f'{sid}: {e}')
    for where, t in texts:
        for h in HONORIFICS:
            t = t.replace(h, '')
        if ARABIC.search(t):
            errors.append(f'{where}: typed Arabic is not allowed; scripture comes only from arabic_ref')
    total = sum(sc.get('seconds', 0) for sc in scenes if isinstance(sc.get('seconds'), (int, float)))
    if s.get('format') == '9x16' and total > 180:
        errors.append(f'9x16 is {total}s; keep Shorts and Reels within 180s')
    return errors, s, claims

def sha_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def arabic(ref):
    src = cleared().get('arabic_text')
    if not src:
        raise Refused('no licensed Arabic text is cleared yet')
    for line in (ROOT / src).read_text(encoding='utf-8').splitlines():
        parts = line.split('|')
        if len(parts) == 3 and f'{parts[0]}:{parts[1]}' == ref:
            sys.path.insert(0, str(BRAND / 'typography'))
            from check_arabic import missing
            bad = missing(parts[2], 'ScheherazadeNew-Regular.ttf')
            if bad:
                raise Refused(f'font cannot draw {ref}: {bad}')
            return parts[2]
    raise Refused(f'ayah {ref} not found in the licensed text')

def require_valid(ep):
    errors, s, claims = check(ep)
    if errors:
        raise Refused('\n'.join(errors))
    return s, claims

# ---------- approvals ----------
def fingerprint(ep, stage):
    base = [ep / 'dossier.json', ep / 'script.json', ROOT / 'configuration/cleared.json']
    if stage == 'publish':
        base += [ep / 'render/video.mp4'] + sorted((ep / 'publishing/package').glob('*'))
    return sha(*base)

def approved(ep, stage):
    a = load(ep / 'approvals.json', {}).get(stage)
    if not a or a['hash'] != fingerprint(ep, stage):
        raise Refused(f'no current {stage} approval (never given, or something changed since)')
    return a

def approve(ep, stage, by, words):
    require_valid(ep)
    if stage == 'publish':
        current_render(ep)
        if not list((ep / 'publishing/package').glob('*')):
            raise Refused('package first')
    if not by.strip() or not words.strip():
        raise Refused('record who approved and their words')
    a = load(ep / 'approvals.json', {})
    a[stage] = {'by': by, 'words': words, 'when': datetime.datetime.now(datetime.UTC).isoformat(), 'hash': fingerprint(ep, stage)}
    (ep / 'approvals.json').write_text(json.dumps(a, indent=1, ensure_ascii=False))

# ---------- render ----------
def data_uri(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(pathlib.Path(p).read_bytes()).decode()

def overlay_html(sc, w, h, safe):
    fonts = ''.join(f"@font-face{{font-family:{n};src:url({data_uri(BRAND / 'typography/fonts' / f, 'font/ttf')})}}"
                    for n, f in [('EN', 'SourceSans3.ttf'), ('AR', 'ScheherazadeNew-Regular.ttf'), ('HD', 'EBGaramond.ttf')])
    x0, y0, x1, y1 = safe
    e = lambda t: html.escape(str(t))
    parts = []
    if 'heading' in sc:
        parts.append(f"<div style='font:600 76px HD,AR'>{e(sc['heading'])}</div>")
    if 'arabic_ref' in sc:
        parts.append(f"<hr><div dir=rtl lang=ar style='font:64px/1.9 AR'>{e(arabic(sc['arabic_ref']))}</div>")
    if 'translation' in sc:
        parts.append(f"<div>{e(sc['translation']['text'])}</div><small>{e(sc['translation']['edition'])}</small>")
    if 'arabic_ref' in sc:
        parts.append(f"<hr><small>Qur'an {e(sc['arabic_ref'])}</small>")
    caption = sc.get('caption', sc.get('narration', ''))
    if caption:
        parts.append(f'<div>{e(caption)}</div>')
    for k in ('qualifier', 'reference'):
        if sc.get(k):
            parts.append(f'<small>{e(sc[k])}</small>')
    mark = data_uri(BRAND / 'banners/watermark_150_transparent.png', 'image/png')
    return (f"<meta charset=utf-8><style>{fonts}html,body{{margin:0;width:{w}px;height:{h}px;background:transparent}}"
            f"#box{{position:absolute;left:{x0}px;width:{x1 - x0}px;bottom:{h - y1}px;text-align:center;color:#F7F2E7;font:46px/1.3 EN,AR}}"
            f"#in{{display:inline-block;background:rgba(31,30,28,.84);padding:24px 30px;max-width:{x1 - x0 - 60}px;overflow-wrap:anywhere}}"
            "#in>*{margin:8px 0}small{display:block;font-size:32px;color:#EDE0C4}hr{width:300px;border:0;border-top:3px solid #B08D4A}</style>"
            f"<img src='{mark}' style='position:absolute;left:{x0}px;top:{y0}px;width:110px'>"
            + (f"<div id=box><div id=in>{''.join(parts)}</div></div>" if parts else ''))

def screenshot(jobs, work, safe):
    (work / 'jobs.json').write_text(json.dumps({'jobs': jobs, 'top': safe[1] + 130}))
    r = subprocess.run(['node', str(HERE / 'overlay.js'), str(work / 'jobs.json')], capture_output=True, text=True)
    if r.returncode:
        raise Refused(r.stderr.strip())

def ffmpeg(*args):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        raise Refused('ffmpeg: ' + r.stderr[-800:])

def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration', '-of', 'json', str(p)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)

def srt_time(t):
    ms = round(t * 1000)
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'

def render(ep):
    s, _ = require_valid(ep)
    approved(ep, 'script')
    w, h, safe = FRAME[s['format']]
    out, work = ep / 'render', ep / 'render/work'
    shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True)
    end = {'id': '_end', 'seconds': 4, 'bg': BRAND.parent / f"templates/end-screen_{s['format']}.png"}
    scenes = s['scenes'] + [end]
    jobs = []
    for i, sc in enumerate(s['scenes']):
        page = work / f'{i}.html'; page.write_text(overlay_html(sc, w, h, safe))
        jobs.append({'html': str(page), 'png': str(work / f'{i}.png'), 'w': w, 'h': h})
    screenshot(jobs, work, safe)
    clips, subs, t = [], [], 0.0
    for i, sc in enumerate(scenes):
        d = float(sc['seconds'])
        if 'audio' in sc:  # the picture lasts as long as the recording, never cutting it off
            d = max(d, float(probe(inside(ep, sc['audio']))['format']['duration']))
        bg = sc.get('bg') or ('image' in sc and inside(ep, sc['image']['file']))
        src = ['-loop', 1, '-framerate', 30, '-i', bg] if bg else ['-f', 'lavfi', '-i', f'color=0x1F1E1C:s={w}x{h}:r=30']
        move = f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1'
        if bg and '_end' != sc['id']:
            move += (f",scale={w * 2}:{h * 2},zoompan=z='min(1+0.0004*on,1.08)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={w}x{h}:fps=30")
        inputs, chain = list(src), f'[0:v]{move}[bg]'
        if sc['id'] != '_end':
            inputs += ['-loop', 1, '-i', work / f'{i}.png']
            chain += ';[bg][1:v]overlay=format=auto[o]'
        else:
            chain += ';[bg]null[o]'
        chain += f';[o]fade=t=in:st=0:d=0.3,format=yuv420p[v]'
        a = sum(1 for x in inputs if x == '-i')
        inputs += ['-i', inside(ep, sc['audio'])] if 'audio' in sc else ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
        af = ('loudnorm=I=-14:TP=-1.5,' if 'audio' in sc else '') + 'aresample=48000,aformat=channel_layouts=stereo,apad'
        clip = work / f'{i}.mp4'
        ffmpeg(*inputs, '-filter_complex', f'{chain};[{a}:a]{af}[a]', '-map', '[v]', '-map', '[a]', '-t', d,
               '-r', 30, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 20, '-c:a', 'aac', '-ar', 48000, clip)
        clips.append(clip)
        words = sc.get('caption', sc.get('narration', ''))
        if words:
            subs.append(f'{len(subs) + 1}\n{srt_time(t)} --> {srt_time(t + d)}\n{words}\n')
        t += d
    (work / 'list.txt').write_text(''.join(f"file '{c.name}'\n" for c in clips))
    ffmpeg('-f', 'concat', '-safe', 0, '-i', work / 'list.txt', '-c', 'copy', '-movflags', '+faststart', out / 'video.mp4')
    (out / 'captions.srt').write_text('\n'.join(subs))
    info = probe(out / 'video.mp4')
    video = next(x for x in info['streams'] if x['codec_type'] == 'video')
    if (video['width'], video['height']) != (w, h) or abs(float(info['format']['duration']) - t) > 0.5 \
            or not any(x['codec_type'] == 'audio' for x in info['streams']):
        raise Refused(f'rendered file failed checks: {info}')
    silent = not any('audio' in sc for sc in s['scenes'])
    (out / 'render.json').write_text(json.dumps({'inputs': input_hash(ep, s), 'video': sha(out / 'video.mp4'),
                                                 'seconds': t, 'silent': silent}))
    shutil.rmtree(work)
    return t, silent

def input_hash(ep, s):
    media = [inside(ep, sc['image']['file']) for sc in s['scenes'] if 'image' in sc]
    media += [inside(ep, sc['audio']) for sc in s['scenes'] if 'audio' in sc]
    return sha(ep / 'script.json', ep / 'dossier.json', *media)

def current_render(ep):
    s = load(ep / 'script.json')
    r = load(ep / 'render/render.json')
    if r['inputs'] != input_hash(ep, s) or r['video'] != sha(ep / 'render/video.mp4'):
        raise Refused('video is out of date; render again')
    return r

# ---------- publishing package ----------
def package(ep):
    s, claims = require_valid(ep)
    r = current_render(ep)
    used = [claims[i] for i in dict.fromkeys(i for sc in s['scenes'] for i in sc.get('claims') or [])]
    sources = []
    for c in used:
        for x in c['sources']:
            line = x['ref'] + (f" ({x['grading']}, {x['grading_authority']})" if x.get('type') == 'hadith' else '') + f" — {x['url']}"
            if line not in sources:
                sources.append(line)
    tags = ['#IslamicHistory', '#TheIslamicChronicle'] + s.get('hashtags', [])
    body = f"{s['description']}\n\nSources:\n" + '\n'.join(f'- {x}' for x in sources) if sources else s['description']
    text = f"{body}\n\n{' '.join(tags[:5])}"
    out = ep / 'publishing/package'
    shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
    # shortcut: length limits are working values not confirmed on official pages; confirm at upload
    limits = {'youtube': 5000, 'instagram': 2200, 'facebook': 2200, 'snapchat': 2200}
    notes = []
    for name, limit in limits.items():
        t = text
        if len(t) > limit:
            t = f"{s['description']}\n\nFull source list: see the YouTube description.\n\n{' '.join(tags[:5])}"
            notes.append(f'{name}: sources too long for the caption')
        (out / f'{name}.txt').write_text(f"TITLE: {s['title']}\n\n{t}\n")
    (out / 'sources.md').write_text(f"# Sources — {s['title']}\n\n" + ''.join(f'- {x}\n' for x in sources))
    (out / 'captions.srt').write_text((ep / 'render/captions.srt').read_text())
    if r['silent']:
        notes.append('video has NO sound')
    if s['format'] == '16x9':
        page = out.parent / 'thumb.html'
        page.write_text(overlay_html({'heading': s['title']}, 1280, 720, (60, 40, 1220, 680)))
        screenshot([{'html': str(page), 'png': str(out / 'thumbnail.png'), 'w': 1280, 'h': 720,
                     'background': '#1F1E1C'}], out.parent, (60, 40, 1220, 680))
        page.unlink(); (out.parent / 'jobs.json').unlink()
    return notes

def queue(ep):
    require_valid(ep)
    if (ROOT / 'publishing/STOP').exists():
        raise Refused('publishing/STOP exists: all publishing is stopped')
    current_render(ep)
    approved(ep, 'publish')
    dest = ROOT / 'publishing/queue' / ep.name
    if dest.exists() or any(ep.name == l.split()[1] for l in log_lines() if l.split()[2] == 'published'):
        raise Refused('already queued or published')
    shutil.copytree(ep / 'publishing/package', dest)
    shutil.copy(ep / 'render/video.mp4', dest / 'video.mp4')
    return dest

def log_lines():
    p = ROOT / 'publishing/logs/publications.log'
    return p.read_text().splitlines() if p.exists() else []

def published(ep, platform, url):
    """Record a manual upload the owner reports."""
    if not url.startswith('https://'):
        raise Refused('give the https link of the live post')
    approved(ep, 'publish')
    p = ROOT / 'publishing/logs/publications.log'; p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('a') as f:
        f.write(f'{datetime.date.today()} {ep.name} published {platform} {url}\n')

def new(name):
    if not re.fullmatch(r'\d{3}-[a-z0-9-]+', name):
        raise Refused('episode name looks like 001-beginning-of-creation')
    ep = ROOT / 'episodes' / name
    for d in ('research', 'audio', 'visuals', 'captions', 'scripts', 'render', 'publishing'):
        (ep / d).mkdir(parents=True, exist_ok=True)
    for f, blank in [('dossier.json', {'subject': '', 'claims': [], 'disagreements': [], 'excluded': []}),
                     ('script.json', {'title': '', 'description': '', 'format': '9x16', 'hashtags': [], 'scenes': []})]:
        if not (ep / f).exists():
            (ep / f).write_text(json.dumps(blank, indent=1))
    return ep

def main():
    p = argparse.ArgumentParser()
    p.add_argument('command', choices=['new', 'check', 'approve', 'render', 'package', 'queue', 'published'])
    p.add_argument('episode')
    p.add_argument('extra', nargs='*', help='approve: script|publish | published: platform url')
    p.add_argument('--by', default=''); p.add_argument('--words', default='')
    a = p.parse_args()
    try:
        if a.command == 'new':
            print(new(a.episode)); return
        ep = ROOT / 'episodes' / a.episode
        if a.command == 'check':
            s, _ = require_valid(ep); print(f"OK: {len(s['scenes'])} scenes. Human review is still required.")
        elif a.command == 'approve':
            if len(a.extra) != 1 or a.extra[0] not in ('script', 'publish'):
                raise Refused('approve <episode> script|publish --by NAME --words "..."')
            approve(ep, a.extra[0], a.by, a.words); print(f'{a.extra[0]} approval recorded for {a.by}')
        elif a.command == 'render':
            t, silent = render(ep); print(f'rendered {t:.1f}s' + (' (NO sound)' if silent else ''))
        elif a.command == 'package':
            print('package ready', *package(ep), sep='\n  ')
        elif a.command == 'queue':
            print(f'ready for manual upload: {queue(ep)}')
        else:
            if len(a.extra) != 2:
                raise Refused('published <episode> <platform> <url>')
            published(ep, *a.extra); print('recorded')
    except (Refused, json.JSONDecodeError) as e:
        sys.exit(f'REFUSED: {e}')

if __name__ == '__main__':
    sys.dont_write_bytecode = True
    main()
