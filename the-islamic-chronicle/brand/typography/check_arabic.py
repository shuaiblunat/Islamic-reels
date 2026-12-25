"""Refuse Arabic text a font cannot draw, so the renderer never silently substitutes another font.
Run: uv run --with fonttools python check_arabic.py            (coverage table + self-check)
"""
import pathlib, unicodedata
from fontTools.ttLib import TTFont

FONTS = pathlib.Path(__file__).parent / 'fonts'
ALLOWED_EXTRA = {0x20, 0x0A, 0x200C, 0x200D}  # space, newline, joiners

def missing(text, font_file):
    """Code points in text that are not Arabic-or-spacing, or that the font lacks."""
    if not any(unicodedata.category(c) == 'Lo' and unicodedata.name(c, '').startswith('ARABIC') for c in text):
        return ['no Arabic letters in text']  # vowel marks alone are not text
    cmap = TTFont(FONTS / font_file).getBestCmap()
    bad = []
    for c in dict.fromkeys(text):
        o = ord(c)
        if o in ALLOWED_EXTRA:
            continue
        arabic = 0x0600 <= o <= 0x06FF or 0x0750 <= o <= 0x077F or 0x08A0 <= o <= 0x08FF or 0xFD3E <= o <= 0xFD3F
        if not arabic or o not in cmap:
            bad.append(f'U+{o:04X} {unicodedata.name(c, "?")}')
    return bad

# marks and letters that fully vowelled and Qur'anic-orthography text can use
RANGES = [(0x0621, 0x063A), (0x0640, 0x065F), (0x0670, 0x0671), (0x06D6, 0x06ED), (0x08F0, 0x08F2)]

if __name__ == '__main__':
    wanted = ''.join(chr(o) for a, b in RANGES for o in range(a, b + 1))
    for f in sorted(FONTS.glob('*.ttf')):
        if f.name.startswith(('EB', 'Source')):
            continue
        m = missing(wanted, f.name)
        print(f'{f.name}: {len(wanted) - len(m)}/{len(wanted)}', ', '.join(x.split()[0] for x in m))
    ok = 'التَّارِيخُ الإِسْلَامِيُّ'
    for f in ('AmiriQuran-Regular.ttf', 'ScheherazadeNew-Regular.ttf'):
        assert missing(ok, f) == []
        assert missing(ok + 'A', f), 'Latin letter must be refused'
        assert missing(ok + '\ufffd', f), 'replacement character must be refused'
        assert missing(ok + '\ufedf', f), 'presentation forms must be refused: source text is corrupted'
        assert missing(ok + '\u200f', f), 'hidden direction mark must be refused'
        for empty in ('', '  \n', '\u064E\u064F', '\u060C'):
            assert missing(empty, f), 'text without letters must be refused'
    print('self-check passed')
