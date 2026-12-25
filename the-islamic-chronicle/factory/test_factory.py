"""End-to-end test on made-up, non-religious placeholder content in a temporary folder.
Run: uv run --with fonttools python test_factory.py"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, copy

tmp = pathlib.Path(tempfile.mkdtemp())
os.environ['CHRONICLE_ROOT'] = str(tmp)
sys.dont_write_bytecode = True
import factory as F

(tmp / 'configuration').mkdir()
CLEAR = {'audio': {}, 'translations': {}, 'arabic_text': None}
def clear(**kw): (tmp / 'configuration/cleared.json').write_text(json.dumps({**CLEAR, **kw}))
clear()
ep = F.new('999-test')
SRC = {'type': 'history', 'ref': 'TEST, not a real source', 'url': 'https://example.org/x', 'retrieved': '2026-12-25',
       'passage': 'placeholder', 'checked_by': 'test'}
D = {'claims': [{'id': 'c1', 'text': 'Placeholder claim', 'category': 'R', 'status': 'CLAIM VERIFIED', 'sources': [SRC]}]}
S = {'title': 'Pipeline test <&>', 'description': 'Placeholder only.', 'format': '9x16',
     'scenes': [{'id': 's1', 'seconds': 2, 'narration': 'This is a test. It is not Islamic content.', 'claims': ['c1']},
                {'id': 's2', 'seconds': 1, 'caption': 'Second scene', 'no_claims': 'test'}]}
def write(d=D, s=S):
    (ep / 'dossier.json').write_text(json.dumps(d)); (ep / 'script.json').write_text(json.dumps(s, ensure_ascii=False))

def refused(fn, needle):
    try:
        fn()
    except F.Refused as e:
        assert needle in str(e), f'wanted {needle!r} got {e}'
        return
    raise AssertionError(f'not refused: {needle}')

def bad(needle, claim=None, source=None, scene=None, script=None):
    d, s = copy.deepcopy(D), copy.deepcopy(S)
    d['claims'][0]['sources'][0].update(source or {}); d['claims'][0].update(claim or {})
    s['scenes'][0].update(scene or {}); s.update(script or {})
    write(d, s); refused(lambda: F.require_valid(ep), needle)

write(); F.require_valid(ep)
bad('cannot be used', claim={'status': 'UNRESOLVED'})
bad('never be marked', claim={'category': 'U'})
bad('qualifier', claim={'status': 'DISPUTED'})
bad('qualifier', claim={'category': 'D'})
bad('every source needs', source={'passage': ' '})
bad('every source needs', source={'url': 'http://x'})
bad('every source needs', claim={'sources': []})
bad('needs a checked quran source', claim={'category': 'Q'})
bad('ref must look like', claim={'category': 'Q'}, source={'type': 'quran', 'ref': '115:1'})
bad('hadith needs', claim={'category': 'H'}, source={'type': 'hadith'})
bad('sahih or hasan', claim={'category': 'H'}, source={'type': 'hadith', 'collection': 'T', 'number': '1', 'grading': "da'if", 'grading_authority': 'T'})
bad('unknown claim', scene={'claims': ['zz']})
bad('no_claims', scene={'claims': []})
bad('typed Arabic', scene={'narration': 'بِسْمِ'})
bad('typed Arabic', script={'title': 'ﻻ'})
bad('audio is not in', scene={'audio': 'script.json'})
bad('inside the episode', scene={'image': {'file': '../../configuration/cleared.json', 'source': 'x', 'licence': 'x'}})
bad('image needs', scene={'image': {'file': 'script.json'}})
bad('translation edition', scene={'translation': {'edition': 'X', 'text': 'y'}})
bad('no licensed Arabic', scene={'arabic_ref': '1:1'})
bad('within 180s', script={'scenes': [dict(S['scenes'][0], id=f'a{i}', seconds=60) for i in range(4)]})
honour = copy.deepcopy(S); honour['scenes'][0]['narration'] = 'Adam عليه السلام'; write(s=honour); F.require_valid(ep)

write()
refused(lambda: F.render(ep), 'no current script approval')
refused(lambda: F.approve(ep, 'script', '', 'x'), 'record who')
F.approve(ep, 'script', 'test', 'test approval')
t, silent = F.render(ep)
assert t == 7 and silent, (t, silent)
refused(lambda: F.queue(ep), 'no current publish approval')
assert F.package(ep) == ['video has NO sound']
assert 'TEST, not a real source' in (ep / 'publishing/package/youtube.txt').read_text()
F.approve(ep, 'publish', 'test', 'test approval')
(tmp / 'publishing').mkdir(exist_ok=True); (tmp / 'publishing/STOP').touch()
refused(lambda: F.queue(ep), 'STOP'); (tmp / 'publishing/STOP').unlink()
(ep / 'publishing/package/youtube.txt').write_text('tampered')
refused(lambda: F.queue(ep), 'no current publish approval')
F.package(ep); F.approve(ep, 'publish', 'test', 'again')
dest = F.queue(ep); assert (dest / 'video.mp4').exists()
refused(lambda: F.queue(ep), 'already queued')
changed = copy.deepcopy(S); changed['scenes'][1]['caption'] = 'changed'; write(s=changed)
refused(lambda: F.render(ep), 'no current script approval')
refused(lambda: F.current_render(ep), 'out of date')

# overflow is refused
long = copy.deepcopy(S); long['scenes'][0]['narration'] = 'word ' * 600; write(s=long)
F.approve(ep, 'script', 'test', 'x'); refused(lambda: F.render(ep), 'too much text')

# cleared Arabic (ordinary words, NOT scripture), image, audio, long format with thumbnail
(tmp / 'ar.txt').write_text('1|1|التَّارِيخُ الإِسْلَامِيُّ\n', encoding='utf-8')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=d=3', str(ep / 'audio/tone.wav')], check=True)
shutil.copy(F.BRAND / 'logos/concepts/concept-A-heritage-gateway.png', ep / 'visuals/bg.png')
clear(arabic_text='ar.txt', audio={F.sha_file(ep / 'audio/tone.wav'): {'what': 'test tone'}})
long = copy.deepcopy(S); long['format'] = '16x9'
long['scenes'][0].update(arabic_ref='1:1', audio='audio/tone.wav', image={'file': 'visuals/bg.png', 'source': 'ours', 'licence': 'ours'}, narration='Test')
write(s=long); F.approve(ep, 'script', 'test', 'x')
t, silent = F.render(ep); assert abs(t - 8) < 0.1 and not silent, (t, silent)
assert F.package(ep) == [] and (ep / 'publishing/package/thumbnail.png').exists()
if len(sys.argv) > 1:
    shutil.copy(ep / 'render/video.mp4', sys.argv[1])
shutil.rmtree(tmp)
print('factory tests passed')
