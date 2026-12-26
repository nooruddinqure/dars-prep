"""Diagram parts for presentation decks: ayah reveal, flows, flowcharts, plots, balance scale, picture slots.
Everything is ordinary PowerPoint shapes, so each part can be animated and edited.
Reading order is right to left: the first item stands on the right.

Rules for the screen (checked by legible_check.py): no text below 32 pt, ayat and ahadith with their translation at
least 40 pt, dark text on very light fills or white text on very dark fills, content up to the edge of the slide."""
import math, os, re, unicodedata
from comp import *
import lib
from lib import slot

WIDE_BG = {'content': os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'theme', 'wide_bg.png')}
L, W = 0.28, 12.773            # the whole width of the slide
R = L + W
Y0, Y1 = 1.06, 7.26            # content band
GREEN, TEXT, GOLD = '0B3D2C', '0E2A1E', '5C4308'      # darker than in the reading deck
RED, ROSE, LEAF, SAND, CLAY = '7D1507', 'FFEFEA', '0A4F30', 'FFF3CC', '5E3216'
MINT = 'E3F4E8'
lib.KEY = KEY = RED            # key words on light fills
YELLOW = 'E0B94A'              # lines and arrows only, never text
LIGHT = 'FFE394'               # key words and accents on dark fills
_MAQ = re.compile('([\u0670\u064B\u064E])(\u06E4?)\u06CC(?![\u064B-\u0652\u0670])')

STYLE = {  # fill, alpha, line, lw, heading, arabic, text
    'white': (WHITE, 100, GOLD, 1.25, GREEN, GREEN, TEXT),
    'sand': (SAND, 100, GOLD, 1.5, GOLD, GREEN, TEXT),
    'mint': (MINT, 100, LEAF, 1.5, GREEN, GREEN, TEXT),
    'dark': (GREEN, 100, YELLOW, 1.5, LIGHT, WHITE, WHITE),
    'gold': (GOLD, 100, YELLOW, 1.5, LIGHT, WHITE, WHITE),
    'red': (ROSE, 100, RED, 1.75, RED, RED, TEXT),
    'alarm': (RED, 100, None, 1.0, LIGHT, WHITE, WHITE),
}


def est(t, size):
    """width in inches of a line of Urdu or Arabic at `size` points (coefficients fitted to PowerPoint's own measurements;
    single lines stay within about a tenth of it)"""
    t = re.sub(r'[{}\[\]*]', '', t)
    marks = sum(unicodedata.category(c) == 'Mn' for c in t)
    sp, sal, dash, dig = t.count(' ') + t.count('\u00a0'), t.count('ﷺ'), t.count('—'), sum(c in '۰۱۲۳۴۵۶۷۸۹' for c in t)
    letters = len(t) - marks - sp - sal - dash - dig
    if marks > len(t) * .2:
        return size * (letters * .0040 + sp * .0020)
    return size * (letters * .00375 + sp * .00153 + dig * .0051 + sal * .0253 + dash * .0173)


def need(t, size, w, ln, safe=1.09):
    """height in inches that the text takes in a column of width w"""
    return math.ceil(est(t, size) * safe / w) * size * ln / 72


def Q(t):
    return _MAQ.sub('\\1\\2\u0649', t)


def on_dark(s):
    s.shapes[-1] = s.shapes[-1].replace(KEY, LIGHT)


def node(s, x, y, w, h, head=None, ar=None, tr=None, style='white', hs=36, ars=40, ts=None,
         geom='roundRect', align='c', anchor='ctr', pad=0.12, dash=None, adj=5000, avs=None, inset=0):
    """a card: heading, Arabic, text (each optional). With Arabic the text is its translation (40), otherwise 32.
    Sizes are real points, also for Arabic. inset narrows the text (diamonds, circles)"""
    fill, alpha, line, lw, ch, ca, ct = STYLE[style]
    ts = ts or (40 if ar else 32)
    s.box(x, y, w, h, fill=fill, alpha=alpha, line=line, lw=lw, geom=geom, adj=adj, dash=dash, avs=avs)
    P = []
    if head:
        P.append({'text': head, 'size': hs, 'color': ch, 'align': align, 'bold': True})
    if ar:
        P.append({'text': '{' + Q(ar) + '}', 'size': ars / 1.12 + .01, 'color': ca, 'align': align})
    for t in ([tr] if isinstance(tr, str) else tr or []):
        P.append({'text': t, 'size': ts, 'color': ct, 'align': align})
    for p in P:                                    # compact lines, so that a card holds two or three of them
        p['ln'] = 1.62 if p['text'].startswith('{') else 1.6
    if P:
        s.text(x + pad + inset, y + 0.03, w - 2 * (pad + inset), h - 0.06, P, align=align, anchor=anchor, lnf=1.75)
        if style in ('dark', 'gold', 'alarm'):
            on_dark(s)


def arrow(s, x, y, w=0.46, h=0.42, to='left', color=GOLD):
    """block arrow centred on (x, y)"""
    geom = {'left': 'leftArrow', 'right': 'rightArrow', 'down': 'downArrow', 'up': 'upArrow',
            'both': 'leftRightArrow'}[to]
    if to in ('down', 'up'):
        w, h = h, w
    s.box(x - w / 2, y - h / 2, w, h, fill=color, alpha=100, line=None, geom=geom)


def join(s, x1, y1, x2, y2, color=GOLD, lw=3, dash=None, head='triangle'):
    s.line(x1, y1, x2, y2, color=color, lw=lw, dash=dash, head=head)


def label(s, x, y, w, t, size=32, color=TEXT, h=0.66, align='c', bold=False):
    s.text(x, y, w, h, t, size=size, color=color, align=align, bold=bold)


def pill(s, x, y, w, h, t, size=32, fill=GOLD, color=WHITE):
    s.box(x, y, w, h, fill=fill, alpha=100, line=None, adj=50000)
    s.text(x + 0.05, y, w - 0.1, h, t, size=size, color=color, align='c')


def picture(s, x, y, w, h, key, what, fit=False):
    """slot for a picture that stays on the slide; pictures.py fills it from <key>.png. fit: show the whole drawing"""
    lift, s.lift = getattr(s, 'lift', 0), 0
    s.text(x, y, w, h, ['تصویر: ' + what], size=32, color=TEXT, align='c', lnf=1.7)
    s.shapes[-1] = slot(s.shapes[-1], ('fit:' if fit else 'pic:') + key, what)
    s.lift = lift


# ------------------------------------------------------------------ frame of a slide
def canvas(d, sec, t, chip=None, size=40, chip_w=None):
    """content slide: heading on the right, an optional dark chip (reference, ayah) on the left"""
    s = Slide(d, 'content', sec)
    s.nogroup()
    s.lift = 0.0022
    if chip:
        chip_w = chip_w or max(1.7, est(chip, 32) * 1.15 + 0.6)
        s.box(L, 0.2, chip_w, 0.72, fill=GREEN, alpha=100, line=YELLOW, lw=1.5, adj=50000)
        s.text(L + 0.1, 0.2, chip_w - 0.2, 0.72, chip, size=32, color=LIGHT, align='c')
    lw = chip_w + 0.15 if chip else 0
    s.text(L + lw, 0.12, W - lw, 0.84, t, size=size, color=GREEN, align='r', bold=True)
    return s


def T_reveal(d, sec, t, rows, ref, link=None, ar=52, tr=48, ar_w=0.52, gap=0.08, tags=None, tag_w=2.0):
    """Ayah or hadith, phrase by phrase. Order on screen: the link line by itself, then (click) the whole Arabic
    text for recitation, then one click for each phrase's translation. The text takes the largest size up to ar/tr
    that fits, never below 40. tags: a word for each row [(text, style)], shown with the translation"""
    s = canvas(d, sec, t, ref)
    y = Y0
    if link:
        s.click('fade', auto=True)
        pill(s, R - 1.3, y, 1.3, 0.7, 'ربط')
        s.text(L, y, W - 1.45, 0.7, link, size=32, color=TEXT, align='r')
        y += 0.78
    tw = tag_w + gap if tags else 0
    room = Y1 - y - gap * (len(rows) - 1)
    best = None                                    # large text, but rather a little smaller than broken into two lines
    for safe in (1.2, 1.09, 1.0):
        for cut in range(13):
            for share in (ar_w, .48, .45, .42, .56, .39):
                a1, t1 = max(ar - cut, 40), max(tr - cut, 40)
                w1 = (W - tw) * share
                w2 = W - tw - w1 - gap
                each = [max(need(a, a1, w1 - .26, 1.62, safe), need(u, t1, w2 - .26, 1.6, safe)) + .05 for a, u in rows]
                broken = sum(need(a, a1, w1 - .26, 1, safe) > a1 / 60 for a, _ in rows) + sum(need(u, t1, w2 - .26, 1, safe) > t1 / 60 for _, u in rows)
                score = (max(sum(each) - room, 0), cut + 4 * broken)
                if best is None or score < best[0]:
                    best = (score, a1, t1, w1, w2, each)
        if best[0][0] == 0:
            break
    else:
        print(f'slide {s.num}: {t}: text may not fit (too tall by {best[0][0]:.2f} in)')
    _, a_, t_, aw, ur, hs = best
    spare = (room - sum(hs)) / len(rows)
    hs = [h + spare for h in hs]
    ys = [y + sum(hs[:i]) + i * gap for i in range(len(rows))]
    s.click('wipe', auto=not link)
    for i, (a, _) in enumerate(rows):
        if i:
            s.then('wipe', 250)
        s.box(R - tw - aw, ys[i], aw, hs[i], fill=GREEN, alpha=100, line=YELLOW, lw=1.0, adj=9000)
        s.text(R - tw - aw + 0.12, ys[i], aw - 0.24, hs[i], [{'text': '{' + Q(a) + '}', 'size': a_ / 1.12 + .01, 'ln': 1.62}], color=WHITE, align='c')
        on_dark(s)
    for i, (_, u) in enumerate(rows):
        if est(u, t_) * 1.1 > ur - .26:            # two lines: the last word never stands alone (a no-break space looks wide, so only here)
            u = re.sub(r' (\S+)$', '\u00a0\\1', u)
        s.click('wipe')
        if tags:
            node(s, R - tag_w, ys[i], tag_w, hs[i], head=tags[i][0], style=tags[i][1], hs=34, pad=.05)
        s.box(L, ys[i], ur, hs[i], fill=WHITE, alpha=100, line=GOLD, lw=1.0, adj=9000)
        s.text(L + 0.12, ys[i], ur - 0.24, hs[i], [{'text': u, 'size': t_, 'ln': 1.6}], color=TEXT, align='c')
    return s


def T_then_now(d, sec, t, then, rule, now, top=None, chip=None, foot=None, size=36, quote=40):
    """occasion of revelation -> general principle -> today"""
    s = canvas(d, sec, t, chip)
    y = Y0
    if top:
        s.click('fade', auto=True)
        h = need(top[0], quote, W - .3, 1.62) + need(top[1], quote, W - .3, 1.6) + .08
        node(s, L, y, W, h, ar=top[0], tr=top[1], style='sand', ars=max(quote, 40), ts=quote)
        y += h + .14
    bot = Y1 - (0.98 if foot else 0)
    g = 0.5
    w = (W - 2 * g) / 3
    for i, (head, body, st, col) in enumerate((('اس وقت', then, 'white', GREEN), ('عام اصول', rule, 'sand', GOLD),
                                              ('آج', now, 'mint', LEAF))):
        x = R - (i + 1) * w - i * g
        s.click('wipe', auto=not top and i == 0)
        if i:
            arrow(s, x + w + g / 2, y + 0.42, color=GOLD)
        s.box(x, y, w, 0.84, fill=col, alpha=100, line=None, adj=12000)
        s.text(x, y, w, 0.84, head, size=36, color=WHITE, align='c', bold=True)
        node(s, x, y + 0.92, w, bot - y - 0.92, tr=body, style=st, ts=size)
    if foot:
        s.click('up')
        node(s, L, Y1 - 0.86, W, 0.86, tr=foot, style='dark', ts=34)
    return s


def num_badge(s, x, y, n, d=0.72):
    s.box(x, y, d, d, fill=GOLD, alpha=100, line=WHITE, lw=1.5, geom='ellipse')
    s.text(x, y, d, d, str(n), size=32, color=WHITE, align='c')


def chain(s, y, h, nodes, gap=0.5, x0=L, w=W, num=False, first_auto=False):
    """cards from right to left with arrows (num: the number sits on the upper edge); nodes: dicts of node() arguments (+ 'w' as a relative width)"""
    rel = [n.pop('rel', 1) for n in nodes]
    unit = (w - gap * (len(nodes) - 1)) / sum(rel)
    x = x0 + w
    for i, (n, r) in enumerate(zip(nodes, rel)):
        cw = unit * r
        x -= cw
        s.click('wipe', auto=first_auto and i == 0)
        if i:
            arrow(s, x + cw + gap / 2, y + h / 2)
        node(s, x, y, cw, h, **n)
        if num:
            num_badge(s, x + cw / 2 - 0.36, y - 0.4, i + 1)
        x -= gap


# ------------------------------------------------------------------ drawings
BOWL = 'M 0 0 L 1000 0 C 960 700 700 1000 500 1000 C 300 1000 40 700 0 0 Z'


def scale(s, cx, y, w, h, right=None, left=None, color=GREEN, pan=1.5):
    """balance scale. right/left: (text, fill) weights"""
    half = w / 2 - pan / 2
    s.box(cx - 0.07, y + 0.1, 0.14, h - 0.25, fill=color, alpha=100, line=None, geom='rect')
    s.box(cx - 0.7, y + h - 0.2, 1.4, 0.2, fill=color, alpha=100, line=None, adj=30000)
    s.line(cx - half, y + 0.18, cx + half, y + 0.18, color=color, lw=6)
    s.box(cx - 0.17, y + 0.01, 0.34, 0.34, fill=YELLOW, alpha=100, line=color, lw=1.5, geom='ellipse')
    for sx, wt in ((cx + half, right), (cx - half, left)):
        py = y + h * 0.68
        s.line(sx, y + 0.18, sx - pan * .45, py, color=GOLD, lw=2)
        s.line(sx, y + 0.18, sx + pan * .45, py, color=GOLD, lw=2)
        if wt:
            s.box(sx - pan * .42, py - 0.72, pan * .84, 0.72, fill=wt[1], alpha=100, line=None, adj=9000)
            s.text(sx - pan * .42, py - 0.72, pan * .84, 0.72, wt[0], size=32, color=WHITE, align='c')
        s.free(sx - pan / 2, py, pan, 0.36, BOWL, fill=GOLD)


def man(s, cx, base, h, robe, trousers=WHITE, cap=WHITE):
    """a man seen from behind (cap, long shirt, trousers); h: height in inches"""
    k = h / 1000
    f = lambda x, y, w, hh, path, c, ln=None: s.free(cx + x * k, base - h + y * k, w * k, hh * k, path, fill=c, line=ln, lw=1.25)
    for x in (-95, 10):                                                        # legs, shoes
        f(x, 700, 85, 270, 'M 80 0 L 960 0 L 880 1000 L 160 1000 Z', trousers, TEXT)
        f(x - 8, 955, 100, 45, 'M 0 1000 C 0 100 1000 100 1000 1000 Z', TEXT)
    f(-215, 255, 90, 370, 'M 1000 0 L 1000 560 L 420 1000 L 0 900 C 60 500 300 80 1000 0 Z', robe, TEXT)      # arms
    f(125, 255, 90, 370, 'M 0 0 L 0 560 L 580 1000 L 1000 900 C 940 500 700 80 0 0 Z', robe, TEXT)
    f(-160, 225, 320, 560, 'M 330 0 L 670 0 C 860 20 930 70 930 160 L 1000 1000 L 0 1000 L 70 160 C 70 70 140 20 330 0 Z', robe, TEXT)
    f(-40, 170, 80, 80, 'M 0 0 L 1000 0 L 1000 1000 L 0 1000 Z', 'C98F63')                # neck
    f(-82, 20, 164, 190, 'M 500 0 C 1000 0 1000 1000 500 1000 C 0 1000 0 0 500 0 Z', '2B1B12')          # head
    f(-84, 5, 168, 95, 'M 0 1000 C 0 -250 1000 -250 1000 1000 Z', cap, TEXT)          # cap


def crate(s, cx, base, w=1.0, h=0.55):
    s.box(cx - w / 2, base - h, w, h, fill='D9A55B', alpha=100, line=CLAY, lw=2, geom='rect')
    for k in (1, 2):
        s.line(cx - w / 2, base - h + k * h / 3, cx + w / 2, base - h + k * h / 3, color=CLAY, lw=1.5)


def woman(s, cx, base, h, robe='26323A'):
    """a woman seen from behind in a full outer garment"""
    k = h / 1000
    s.free(cx - 190 * k, base - h, 380 * k, h, 'M 500 0 C 700 0 740 90 730 190 C 900 260 930 420 1000 1000 L 0 1000 C 70 420 100 260 270 190 C 260 90 300 0 500 0 Z',
           fill=robe, line=TEXT, lw=1.25)


def house(s, cx, base, w, h, wall='F3DDB3', roof=CLAY, door=GREEN):
    """a small house: walls, roof, door, window"""
    s.box(cx - w * .42, base - h * .62, w * .84, h * .62, fill=wall, alpha=100, line=CLAY, lw=1.25, geom='rect')
    s.free(cx - w / 2, base - h, w, h * .42, 'M 500 0 L 1000 1000 L 0 1000 Z', fill=roof)
    s.box(cx + w * .04, base - h * .4, w * .2, h * .4, fill=door, alpha=100, line=None, geom='rect')
    s.box(cx - w * .27, base - h * .4, w * .18, h * .18, fill=WHITE, alpha=100, line=CLAY, lw=1, geom='rect')


def mosque(s, cx, base, w, h):
    """a small mosque: dome, hall, two minarets"""
    for k in (-1, 1):
        s.box(cx + k * w * .44 - w * .045, base - h * .85, w * .09, h * .85, fill=WHITE, alpha=100, line=CLAY, lw=1.25, geom='rect')
        s.free(cx + k * w * .44 - w * .065, base - h, w * .13, h * .17, 'M 0 1000 C 0 400 300 300 500 0 C 700 300 1000 400 1000 1000 Z', fill=LEAF)
    s.free(cx - w * .24, base - h * .95, w * .48, h * .5, 'M 0 1000 C 0 300 350 250 500 0 C 650 250 1000 300 1000 1000 Z', fill=LEAF)
    s.box(cx - w * .36, base - h * .48, w * .72, h * .48, fill=WHITE, alpha=100, line=CLAY, lw=1.25, geom='rect')
    s.free(cx - w * .08, base - h * .34, w * .16, h * .34, 'M 0 1000 L 0 400 C 0 150 300 100 500 0 C 700 100 1000 150 1000 400 L 1000 1000 Z', fill=GREEN)


# outline of Pakistan as on its own maps (with Jammu and Kashmir), simplified from Natural Earth (public domain,
# "ne_10m_admin_0_countries_pak"); x,y in 0..1000 of the box
_PAKISTAN = '''
903,117 907,122 916,117 914,134 929,182 949,189 964,202 966,212 953,223 956,266 971,281 991,285 985,304 1000,324
991,338 984,334 964,352 955,344 952,331 929,342 933,321 914,333 898,302 879,313 865,307 847,289 836,286 805,311
798,308 803,330 799,340 781,356 770,353 773,359 770,367 745,376 730,391 727,400 734,419 728,440 736,447 718,461
693,500 698,514 667,533 644,599 613,620 602,651 589,668 587,681 532,700 512,675 493,692 487,710 463,743 460,770
475,783 496,788 492,833 502,850 522,852 522,873 544,926 538,933 545,947 528,960 519,958 515,945 493,954 486,965
472,965 464,956 432,958 429,953 426,959 421,952 420,980 399,980 391,989 389,984 389,1000 384,998 387,991 382,982
382,994 373,984 372,991 366,989 366,993 361,992 362,982 361,988 353,985 356,972 346,971 343,956 347,951 342,950
338,933 341,933 336,931 341,921 326,914 309,914 314,889 295,855 285,858 280,867 292,861 301,866 301,872 291,867
256,877 235,874 230,880 208,878 204,887 173,877 176,869 170,869 167,871 171,876 145,875 140,881 141,888 90,883 80,891
82,896 69,886 67,894 47,901 50,888 40,887 43,845 48,841 53,811 68,799 76,800 77,790 84,785 102,779 122,781 129,762
127,748 132,744 124,733 109,737 101,733 105,716 102,659 92,661 81,646 56,637 38,613 26,575 0,539 87,572 145,566
173,574 177,567 194,560 223,562 285,540 293,531 286,524 294,459 304,455 312,439 325,430 330,436 346,438 369,428
369,424 360,422 358,414 379,405 388,391 408,399 410,396 403,395 408,392 417,395 424,408 436,403 450,383 447,344
457,329 454,321 460,314 460,301 487,294 503,280 494,250 485,247 479,234 481,227 515,233 544,225 547,202 539,189
544,187 545,178 566,158 575,140 569,131 574,122 566,94 550,76 571,54 573,45 583,49 582,43 606,25 658,13 689,12 703,18
736,0 747,11 760,5 774,12 777,25 789,22 800,33 808,62 802,74 812,81 816,93 836,86 838,98 856,110 881,118'''


def pakistan(s, x, y, w, fill=LEAF, line=YELLOW, lw=1.5):
    """map of Pakistan, w inches wide; returns its height"""
    h = w / 1.212
    s.free(x, y, w, h, 'M ' + ' L '.join(p.replace(',', ' ') for p in _PAKISTAN.split()) + ' Z', fill=fill, line=line, lw=lw)
    return h
