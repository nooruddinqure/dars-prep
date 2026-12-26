"""Slide templates modelled on the reference deck's slide types."""
from lib import *

TOP, BOT = 1.71, 6.78          # content band below a full title


def card(s, x, y, w, h, kind='white'):
    st = {'white': (WHITE, 92, 1.0), 'cream': (CREAM, 92, 2.0), 'mint': (MINT, 92, 1.0),
          'hl': (MINT, 92, 2.0), 'beige': ('F6F0DE', 95, 1.0)}[kind]
    return s.box(x, y, w, h, fill=st[0], alpha=st[1], line=GOLD, lw=st[2], adj=3500 if w > 4 else 6000)


def footer(s):
    s.nogroup()
    s.text(L, 6.86, 1.2, 0.32, str(s.num), size=18, color=GOLD, align='l')
    if s.section:
        s.text(R - 6.2, 6.86, 6.2, 0.32, s.section, size=18, color=GOLD, align='r')


def title(s, t, sub=None, size=45):
    s.nogroup()
    s.text(L, 0.2, W, 1.35, t, size=size, color=GREEN, align='r', lnf=1.9)
    if sub:
        s.text(L, 1.55, W, 0.62, sub, size=25, color=MUTED, align='r', lnf=1.9)
        return 2.3
    return TOP


def small_title(s, t):
    s.nogroup()
    s.text(L, 0.26, W, 0.8, t, size=35, color=GREEN, align='c', bold=True)


# ------------------------------------------------------------------ title / divider / closing
def T_title(d, top, bism, big, line1, line2, src):
    s = Slide(d, 'title')
    s.text(0.9, 0.44, 11.53, 0.62, top, size=28, color=GOLD, align='c')
    s.text(1.0, 1.1, 11.33, 0.95, '{' + bism + '}', size=45, color=GREEN, align='c')
    s.text(0.7, 2.12, 11.93, 1.6, big, size=60, color=DARK, align='c', lnf=1.9)
    s.text(0.9, 3.86, 11.53, 0.86, line1, size=34, color=GREEN, align='c')
    s.text(0.9, 4.76, 11.53, 0.72, line2, size=27, color=MUTED, align='c')
    s.line(5.07, 5.62, 8.27, 5.62, lw=1.5)
    s.text(0.9, 5.76, 11.53, 1.0, src, size=24, color=MUTED, align='c')
    return s


def T_divider(d, sec, bab, t, sub, ar=False):
    s = Slide(d, 'divider', sec)
    s.text(1.2, 1.72, 10.93, 0.66, bab, size=27, color=GOLD, align='c')
    s.text(0.8, 2.46, 11.73, 1.55, ('{' + t + '}') if ar else t, size=53, color=DARK, align='c')
    s.text(1.1, 4.08, 11.13, 1.18, sub, size=28, color=GREEN, align='c')
    footer(s)
    return s


def T_closing(d, ar, tr, lines):
    s = Slide(d, 'closing')
    s.text(0.8, 1.25, 11.73, 1.9, '{' + ar + '}', size=53, color=GREEN, align='c')
    s.text(1.1, 3.23, 11.13, 1.16, tr, size=29, color=TEXT, align='c')
    s.line(5.17, 4.53, 8.17, 4.53, lw=1.5)
    s.text(1.1, 4.69, 11.13, 1.5, lines, size=29, color=GREEN, align='c')
    return s


# ------------------------------------------------------------------ ayah / hadith slides
def T_ayah(d, sec, t, ar, ref, tr=None, ar_size=46, tr_size=34, ha=None, pre=None):
    """Arabic card + gold reference caption + translation card (reference slide 15)."""
    s = Slide(d, 'ayah', sec)
    small_title(s, t)
    y = 1.2
    if pre:   # e.g. isti'adha / basmala line above the card
        s.click('fade'); s.text(L, y, W, 0.55, '{' + pre + '}', size=28, color=GOLD, align='c'); y += 0.62
    if ha is None:
        ha = 5.1 - (y - 1.2) if not tr else 1.75
    s.click('up')
    card(s, L, y, W, ha, 'cream')
    s.text(L + 0.3, y + 0.1, W - 0.6, ha - 0.2, '{' + ar + '}', size=ar_size, color=GREEN, align='c')
    s.click('fade')
    s.text(L, y + ha + 0.06, W, 0.42, ref, size=22, color=GOLD, align='c')
    if tr:
        y2 = y + ha + 0.56
        s.click('up')
        card(s, L, y2, W, 6.72 - y2, 'white')
        s.text(L + 0.3, y2 + 0.08, W - 0.6, 6.72 - y2 - 0.16, tr, size=tr_size, color=TEXT, align='r')
    footer(s)
    return s


def T_ayah_table(d, sec, t, rows, ref, ar_size=40, tr_size=34, ar_w=0.55, max_rows=None, lnf=1.4, pad=0.03,
                 link=None):
    """Ayah split into meaningful phrases: compact two-column table, Arabic phrase on the right,
    its Urdu translation on the left, one phrase per row. rows: [(arabic, urdu), ...]
    As many phrases per slide as fit at this size; the rest continue on the next slide ('... (جاری)').
    link: one line above the table that ties this ayah to the one before it (the reference then stands beside the title)."""
    import math
    y, bot = 1.45, 6.78
    if max_rows is None:
        natural = max(ar_size * 1.12, tr_size) * lnf / 72 + 2 * pad + 0.04
        max_rows = max(1, int((bot - y) / natural))
    k = math.ceil(len(rows) / max_rows)
    per = math.ceil(len(rows) / k)
    out = []
    for c in range(k):
        part = rows[c * per:(c + 1) * per]
        s = Slide(d, 'ayah', sec)
        small_title(s, t if c == 0 else t + ' (جاری)')
        if link and c == 0:
            s.text(L, 0.3, 3.4, 0.7, ref, size=24, color=GOLD, align='l')
            s.text(L, 0.88, W, 0.42, '**ربط:** ' + link, size=26, color=TEXT, align='c')
        else:
            s.text(L, 0.98, W, 0.42, ref, size=24, color=GOLD, align='c')
        rh = (bot - y) / len(part)
        s.click('up')
        s.table(L, y, W, [W * ar_w, W * (1 - ar_w)], [list(r) for r in part], header=False,
                size=tr_size, ar_cols=(0,), row_h=rh, ar_size=ar_size, align='c', lnf=lnf, pad=pad)
        footer(s)
        out.append(s)
    return out


def T_words(d, sec, t, rows, size=30, ar_size=38, col_w=(3.0, 4.2)):
    """Key words of an ayah: word | meaning | what to notice, one word per row."""
    s = Slide(d, 'content', sec)
    y = title(s, t)
    s.click('up')
    s.table(L, y, W, [*col_w, W - sum(col_w)], [['لفظ', 'معنی', 'توجہ طلب بات']] + [list(r) for r in rows],
            size=size, ar_cols=(0,), ar_size=ar_size, row_h=(BOT - y) / (len(rows) + 1), align='c', lnf=1.4, pad=0.03)
    footer(s)
    return s


def T_two_ayah(d, sec, t, items, ar_size=34, tr_size=26, split=0.5):
    """Two stacked cards, each: Arabic line, translation, reference (reference slide 23)."""
    s = Slide(d, 'ayah', sec)
    small_title(s, t)
    y0, gap = 1.2, 0.2
    tot = 6.72 - y0 - gap
    hs = [tot * split, tot * (1 - split)]
    y = y0
    for (ar, tr, ref), h in zip(items, hs):
        s.click('up')
        card(s, L, y, W, h, 'cream' if not tr else 'white')
        paras = [{'text': '{' + ar + '}', 'size': ar_size, 'align': 'c', 'color': GREEN}]
        if tr:
            paras.append({'text': tr, 'size': tr_size, 'align': 'c', 'color': TEXT})
        if ref:
            paras.append({'text': ref, 'size': 20, 'align': 'c', 'color': GOLD})
        s.text(L + 0.3, y + 0.08, W - 0.6, h - 0.16, paras, align='c')
        y += h + gap
    footer(s)
    return s


# ------------------------------------------------------------------ text layouts
def T_bullets(d, sec, t, items, sub=None, top=None, image=None, size=30, note=None, top_h=1.95, bullet='u'):
    """Optional word-study card on top (reference slide 16), bullet card, optional picture slot
    on the left (reference slide 47) and optional highlighted note at the bottom."""
    s = Slide(d, 'content', sec)
    y = title(s, t, sub)
    bot = BOT
    if note:
        bot = BOT - 1.0
    if top:
        word, gloss = top
        s.click('up')
        card(s, L, y, W, top_h, 'cream')
        s.text(L + 0.3, y + 0.08, W - 0.6, top_h * 0.52, '{' + word + '}', size=44, color=GREEN, align='c')
        s.text(L + 0.3, y + top_h * 0.55, W - 0.6, top_h * 0.4, gloss, size=29, color=TEXT, align='c')
        y += top_h + 0.22
    x, w = L, W
    if image:
        iw = 5.0
        s.click('fade')
        s.placeholder(L, y, iw, bot - y, image)
        x, w = L + iw + 0.22, W - iw - 0.22
    s.click('up')
    card(s, x, y, w, bot - y, 'white')
    s.text(x + 0.35, y + 0.12, w - 0.7, bot - y - 0.24, items, size=size, bullet=bullet, after=size * 0.25)
    if note:
        s.click('up')
        card(s, L, BOT - 0.82, W, 0.82, 'mint')
        s.text(L + 0.3, BOT - 0.82, W - 0.6, 0.82, note, size=28, color=DARK, align='c')
    footer(s)
    return s


def T_para(d, sec, t, paras, sub=None, size=29, note=None):
    s = Slide(d, 'content', sec)
    y = title(s, t, sub)
    bot = BOT - (1.0 if note else 0)
    s.click('up')
    card(s, L, y, W, bot - y, 'white')
    s.text(L + 0.35, y + 0.15, W - 0.7, bot - y - 0.3, paras, size=size, after=size * 0.3)
    if note:
        s.click('up')
        card(s, L, BOT - 0.82, W, 0.82, 'mint')
        s.text(L + 0.3, BOT - 0.82, W - 0.6, 0.82, note, size=28, color=DARK, align='c')
    footer(s)
    return s


def _col(s, x, y, w, h, c, size):
    """one comparison column: header band, optional Arabic key-phrase, bullets"""
    prim = c.get('primary', False)
    card(s, x, y, w, h, 'hl' if prim else 'white')
    s.box(x + 0.12, y + 0.12, w - 0.24, 0.9, fill=GOLD if prim else BEIGE, alpha=100, line=GREEN, lw=0.75, adj=8000)
    s.text(x + 0.14, y + 0.12, w - 0.28, 0.9, c['head'], size=c.get('hsize', 32), color=WHITE if prim else TEXT, align='c')
    yy = y + 1.12
    if c.get('kw'):
        kh = c.get('kh', 0.85)
        s.text(x + 0.2, yy, w - 0.4, kh, c['kw'] if '{' in c['kw'] else '{' + c['kw'] + '}', size=c.get('kwsize', 30), color=GREEN, align='c')
        yy += kh + 0.05
    if c.get('items'):
        s.text(x + 0.3, yy, w - 0.6, y + h - yy - 0.1, c['items'], size=c.get('size', size),
               bullet=c.get('bullet', 'u'), after=size * 0.2, anchor='t')


def T_two_col(d, sec, t, right, left, sub=None, note=None, size=27, note_size=28):
    """Two comparison columns (reference slide 19). `right` is read first."""
    s = Slide(d, 'content', sec)
    y = title(s, t, sub)
    bot = BOT - (1.05 if note else 0)
    cw = (W - 0.3) / 2
    s.click('up'); _col(s, L + cw + 0.3, y, cw, bot - y, right, size)
    s.click('up'); _col(s, L, y, cw, bot - y, left, size)
    if note:
        s.click('up')
        card(s, L, BOT - 0.85, W, 0.85, 'mint')
        s.text(L + 0.3, BOT - 0.85, W - 0.6, 0.85, note, size=note_size, color=DARK, align='c')
    footer(s)
    return s


def T_word_study(d, sec, t, word, gloss, rows, sub=None, word_size=60, gloss_size=34, key_size=34, val_size=34,
                 split=0.4):
    """Word study filling the width: right column = big Arabic word card with its meaning,
    left column = stacked key/value cards, key and value on one line (key read first, on the right).
    rows: [(key, value), ...]; wrap Arabic keys in {...}."""
    s = Slide(d, 'content', sec)
    y = title(s, t, sub)
    gap = 0.3
    rw = W * split
    lw = W - rw - gap
    xr = R - rw
    s.click('up')
    card(s, xr, y, rw, BOT - y, 'cream')
    h = BOT - y
    s.text(xr + 0.2, y + 0.15, rw - 0.4, h * 0.45, '{' + word + '}', size=word_size, color=GREEN, align='c')
    s.line(xr + rw * 0.25, y + h * 0.5, xr + rw * 0.75, y + h * 0.5, lw=1.5)
    lines = gloss.split('\n')
    paras = [{'text': ln, 'size': gloss_size * (0.85 if len(lines) > 1 and j == 0 else 1),
              'color': GOLD if len(lines) > 1 and j == 0 else TEXT, 'align': 'c'} for j, ln in enumerate(lines)]
    s.text(xr + 0.25, y + h * 0.53, rw - 0.5, h * 0.44, paras, size=gloss_size, color=TEXT, align='c', lnf=1.8)
    n = len(rows)
    rg = 0.22
    rh = (BOT - y - rg * (n - 1)) / n
    kw = lw * 0.42
    for i, (k, v) in enumerate(rows):
        yy = y + i * (rh + rg)
        s.click('up')
        card(s, L, yy, lw, rh, 'white')
        s.box(L + lw - kw, yy, kw, rh, fill=MINT, alpha=100, line=GOLD, lw=1.0, adj=6000)
        s.text(L + lw - kw + 0.1, yy, kw - 0.2, rh, k, size=key_size, color=GREEN, align='c', bold=True)
        s.text(L + 0.2, yy, lw - kw - 0.35, rh, v, size=val_size, color=TEXT, align='c')
    footer(s)
    return s


def T_flow(d, sec, t, cards, sub=None, note=None, ch=None, head_size=28, ar_size=29, sub_size=23, note_size=28):
    """Cards read right-to-left with arrows between them (reference slide 4)."""
    s = Slide(d, 'content', sec)
    y = title(s, t, sub)
    n = len(cards)
    gap = 0.5
    cw = (W - gap * (n - 1)) / n
    bot = BOT - (1.05 if note else 0)
    h = ch or (bot - y)
    for i, c in enumerate(cards):
        x = R - (i + 1) * cw - i * gap
        s.click('fade' if not c.get('hl') else 'up')
        card(s, x, y, cw, h, 'hl' if c.get('hl') else 'white')
        cy = y + 0.14
        if c.get('n') is not None:
            s.circle_num(x + cw / 2 - 0.3, cy, 0.6, c['n'], size=22); cy += 0.68
        paras = [{'text': c['head'], 'size': head_size, 'color': GREEN, 'align': 'c', 'bold': True}]
        if c.get('ar'):
            paras.append({'text': '{' + c['ar'] + '}', 'size': ar_size, 'color': GREEN, 'align': 'c'})
        if c.get('sub'):
            paras.append({'text': c['sub'], 'size': sub_size, 'color': TEXT, 'align': 'c'})
        s.text(x + 0.1, cy, cw - 0.2, y + h - cy - 0.1, paras, anchor='t', align='c')
        if i < n - 1:
            s.arrow_left(x - gap / 2 - 0.15, y + h / 2 - 0.15, 0.3)
    if note:
        s.click('up')
        card(s, L, BOT - 0.85, W, 0.85, 'mint')
        s.text(L + 0.3, BOT - 0.85, W - 0.6, 0.85, note, size=note_size, color=DARK, align='c')
    footer(s)
    return s


def T_grid(d, sec, t, cards, cols=3, sub=None, note=None, head_size=27, body_size=22, ar_size=28, num=True):
    """Grid of numbered cards (reference slide 13), filled right-to-left, top-to-bottom."""
    s = Slide(d, 'content', sec)
    y0 = title(s, t, sub)
    bot = BOT - (1.05 if note else 0)
    rows = (len(cards) + cols - 1) // cols
    gx, gy = 0.25, 0.22
    cw = (W - gx * (cols - 1)) / cols
    chh = (bot - y0 - gy * (rows - 1)) / rows
    for i, c in enumerate(cards):
        r, k = divmod(i, cols)
        x = R - (k + 1) * cw - k * gx
        y = y0 + r * (chh + gy)
        s.click('fade' if not c.get('hl') else 'up')
        card(s, x, y, cw, chh, 'hl' if c.get('hl') else 'white')
        body = []
        if c.get('ar'):
            body.append({'text': '{' + c['ar'] + '}', 'size': ar_size, 'color': GREEN, 'align': 'r'})
        if c.get('sub'):
            body.append({'text': c['sub'], 'size': body_size, 'color': TEXT, 'align': 'r'})
        if not (num and c.get('n') is not None):
            paras = [{'text': c['head'], 'size': head_size, 'color': GREEN, 'align': 'c', 'bold': True}] + \
                    [dict(p, align='c') for p in body]
            s.text(x + 0.15, y + 0.1, cw - 0.3, chh - 0.2, paras, align='c')
        else:
            s.circle_num(x + cw - 0.68, y + 0.14, 0.52, c['n'], size=20)
            if body:   # heading beside the number, details below at full width
                s.text(x + 0.15, y + 0.12, cw - 0.95, 0.56, c['head'], size=head_size, color=GREEN, align='r', bold=True)
                s.text(x + 0.2, y + 0.76, cw - 0.4, chh - 0.86, body, anchor='t')
            else:      # a single statement: below the number, full width
                s.text(x + 0.2, y + 0.74, cw - 0.4, chh - 0.84, c['head'], size=head_size, color=TEXT, align='r', anchor='t')
    if note:
        s.click('up')
        card(s, L, BOT - 0.85, W, 0.85, 'mint')
        s.text(L + 0.3, BOT - 0.85, W - 0.6, 0.85, note, size=28, color=DARK, align='c')
    footer(s)
    return s


def T_table(d, sec, t, rows, col_w, sub=None, ar_cols=(), size=26, row_h=None, head_size=27, ar_size=None, note=None):
    """rows/col_w in reading order: first column is rightmost."""
    s = Slide(d, 'content', sec)
    y = title(s, t, sub)
    bot = BOT - (1.05 if note else 0)
    rh = row_h or min(0.85, (bot - y) / len(rows))
    s.click('up')
    s.table(L, y, W, col_w, rows, size=size, ar_cols=ar_cols, row_h=rh, head_size=head_size, ar_size=ar_size)
    if note:
        s.click('up')
        card(s, L, BOT - 0.85, W, 0.85, 'mint')
        s.text(L + 0.3, BOT - 0.85, W - 0.6, 0.85, note, size=28, color=DARK, align='c')
    footer(s)
    return s


def T_list(d, sec, t, items, sub=None, size=28, tag_w=2.7, row_h=None):
    """Numbered rows with an optional tag pill on the left (reference slides 2 and 53)."""
    s = Slide(d, 'content', sec)
    y = title(s, t, sub)
    n = len(items)
    gap = 0.14
    rh = row_h or min(0.74, (BOT - y - gap * (n - 1)) / n)
    for i, it in enumerate(items):
        text, tag = it if isinstance(it, tuple) else (it, None)
        yy = y + i * (rh + gap)
        s.click('fade')
        s.box(L, yy, W, rh, fill=WHITE, alpha=92, line=GOLD, lw=1.0, adj=12000)
        dd = min(0.54, rh - 0.08)
        s.circle_num(R - 0.78, yy + (rh - dd) / 2, dd, i + 1, size=20)
        tx_r = R - 0.92
        tx_l = L + (tag_w + 0.2 if tag else 0.2)
        s.text(tx_l, yy, tx_r - tx_l, rh, text, size=size, color=TEXT, align='r')
        if tag:
            s.box(L + 0.14, yy + 0.05, tag_w, rh - 0.1, fill=BEIGE, alpha=75, line=GOLD, lw=0.75, adj=12000)
            s.text(L + 0.18, yy + 0.05, tag_w - 0.08, rh - 0.1, tag, size=21, color=GREEN, align='c')
    footer(s)
    return s


def T_verse(d, sec, t, verses, sub=None, note=None, size=34):
    """One or more couplets, each in its own centred card. verses: [(lines, caption)]."""
    s = Slide(d, 'content', sec)
    y = title(s, t, sub)
    bot = BOT - (1.05 if note else 0)
    n = len(verses)
    gap = 0.22
    if n == 3:     # one couplet across the top, two side by side below
        h = (bot - y - gap) / 2
        cw = (W - gap) / 2
        boxes = [(L, y, W, h), (L + cw + gap, y + h + gap, cw, h), (L, y + h + gap, cw, h)]
    else:
        h = (bot - y - gap * (n - 1)) / n
        boxes = [(L, y + i * (h + gap), W, h) for i in range(n)]
    for (lines, cap), (bx, by, bw, bh) in zip(verses, boxes):
        s.click('up')
        card(s, bx, by, bw, bh, 'cream')
        paras = [{'text': ln, 'size': size, 'color': GREEN, 'align': 'c'} for ln in lines]
        if cap:
            paras.append({'text': cap, 'size': 21, 'color': GOLD, 'align': 'c'})
        s.text(bx + 0.25, by + 0.08, bw - 0.5, bh - 0.16, paras, align='c', lnf=1.75)
    if note:
        s.click('up')
        card(s, L, BOT - 0.85, W, 0.85, 'mint')
        s.text(L + 0.3, BOT - 0.85, W - 0.6, 0.85, note, size=28, color=DARK, align='c')
    footer(s)
    return s
