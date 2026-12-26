"""Legibility of a deck shown on a screen: smallest text, size of ayat/ahadith, contrast of text and its background.
usage: python legible_check.py deck.pptx [smallest=32] [arabic=40] [contrast=7]
Prints one line per problem (slide, what, the text) and the number of problems. Text on the bare slide is measured against cream."""
import re, sys, zipfile

SP = re.compile(r'<p:(?:sp|cxnSp)>(?:(?!</p:(?:sp|cxnSp)>).)*</p:(?:sp|cxnSp)>', re.S)


def lum(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def ratio(a, b):
    a, b = sorted((lum(a), lum(b)))
    return (b + .05) / (a + .05)


def blend(top, alpha, under):
    return ''.join('%02X' % round(int(top[i:i + 2], 16) * alpha + int(under[i:i + 2], 16) * (1 - alpha)) for i in (0, 2, 4))


def main(deck, small=32, arabic=40, contrast=7):
    small, arabic, contrast = float(small), float(arabic), float(contrast)
    z = zipfile.ZipFile(deck)
    names = sorted((n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', n)), key=lambda n: int(re.findall(r'\d+', n)[0]))
    bad = 0
    for no, n in enumerate(names, 1):
        fills = []                                                # (x, y, w, h, colour), in drawing order
        for sp in SP.findall(z.read(n).decode()):
            m = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/><a:ext cx="(\d+)" cy="(\d+)"', sp)
            if not m or 'name="cover:' in sp:
                continue
            x, y, w, h = (int(v) for v in m.groups())
            cx, cy = x + w / 2, y + h / 2
            under = next((c for a, b, c_, d, c in reversed(fills) if a <= cx <= a + c_ and b <= cy <= b + d), 'FCF9EF')
            pr = sp.split('<a:ln')[0]
            f = re.search(r'<p:spPr>.*?<a:solidFill><a:srgbClr val="(\w{6})"(?:/>|>(?:<a:alpha val="(\d+)"/>)?</a:srgbClr>)', pr, re.S)
            if f:
                under = blend(f[1], int(f[2] or 100000) / 100000, under)
                fills.append((x, y, w, h, under))
            seen = set()
            for sz, col, font, t in re.findall(r'<a:rPr[^>]*sz="(\d+)"[^>]*>.*?srgbClr val="(\w{6})".*?latin typeface="([^"]+)".*?<a:t>([^<]*)</a:t>', sp, re.S):
                t = t.replace('\u200f', '').strip()
                if not t:
                    continue
                size = int(sz) / 100
                r = ratio(col, under)
                what = []
                if size < small:
                    what.append(f'size {size:g}')
                if 'Mushaf' in font and len(re.sub('[\u064B-\u0670\u06D6-\u06ED ]', '', t)) > 3 and size < arabic:
                    what.append(f'arabic {size:g}')
                if r < contrast:
                    what.append(f'contrast {r:.1f} ({col} on {under})')
                if what and (tuple(what), t) not in seen:
                    seen.add((tuple(what), t))
                    bad += 1
                    print(no, '|', ', '.join(what), '|', t)
    print(bad, 'legibility problem(s)')


if __name__ == '__main__':
    main(*sys.argv[1:])
