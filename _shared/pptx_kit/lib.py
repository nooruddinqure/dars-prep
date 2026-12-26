"""Slide-building library that reproduces the look of the reference deck
(درسِ پنجم — حَظٌّ عَظِیْم): same backgrounds, fonts, colours, card styles,
push-up transition and fade/rise click animations.

Text rules (RTL safety):
  * Urdu prose -> Jameel Noori Nastaleeq, Arabic -> Al_Mushaf, never a Latin font.
  * Each run is split by font coverage, so a symbol a font lacks never falls back
    to Calibri/Arial in the middle of a line.
  * Neutral characters (digits, dashes, colons, quotes, brackets) are wrapped in
    U+200F so they stay in right-to-left order.
"""
import os, re, zipfile, unicodedata
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont

EMU = 914400
UR = 'Jameel Noori Nastaleeq'
AR = 'Al_Mushaf'

GREEN, DARK, TEXT, GOLD, MUTED = '14523C', '0E2A1E', '1C3B2E', 'B08A2E', '5F7A6C'
BEIGE, MINT, CREAM, WHITE = 'DCCFA8', 'E6F0E6', 'FFFDF5', 'FFFFFF'
ROW1, ROW2 = 'FBF8F0', 'F2EEE0'
KEY = 'A3341F'             # [[key word]] of an ayah or hadith

L, W = 0.62, 12.09          # content left edge / width (inches)
R = L + W
BG = {'title': 'image1.png', 'content': 'image2.png', 'divider': 'image3.png',
      'ayah': 'image4.png', 'closing': 'image9.png'}

# ---------------------------------------------------------------- fonts
_FD = os.path.expandvars(r'%LOCALAPPDATA%/Microsoft/Windows/Fonts/')
def _cmap(part):
    for d in (_FD, 'C:/Windows/Fonts/'):
        for f in os.listdir(d):
            if part in f:
                return set(TTFont(os.path.join(d, f)).getBestCmap())
    raise FileNotFoundError(part)
CMAP = {UR: _cmap('Jameel Noori Nastaleeq Regular'), AR: _cmap('Al Mushaf')}

RLM = '\u200f'
URDU_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
# English punctuation that has an Urdu/Arabic form: never leave the Latin one in RTL text
URDU_PUNCT = str.maketrans({',': '،', ';': '؛', '?': '؟', '%': '٪', '.': '۔', '*': '٭'})
# mis-read waqf signs from the transcription that the Quran font lacks
AR_FIX = str.maketrans({'ک': 'ك', 'ہ': 'ه', 'ی': 'ي', 'ۃ': 'ة', 'ۡ': 'ْ',
                        'ڰ': None, 'ڏ': None, 'ٻ': None, 'ڬ': None, 'ۥ': None,
                        '\u200f': None})


ROMAN = {'i': '۱', 'ii': '۲', 'iii': '۳', 'iv': '۴', 'v': '۵', 'vi': '۶', 'vii': '۷', 'viii': '۸'}


def norm_ur(t):
    # Latin list markers ("ii. ", "3. ") flip sides in RTL text: use Urdu numbering "۲۔ "
    t = re.sub(r'(?<![\w.])(viii|vii|vi|iv|v|iii|ii|i)\.\s', lambda m: ROMAN[m.group(1)] + '۔ ', t)
    t = re.sub(r'(?<![\d.])(\d{1,2})\.\s', r'\1۔ ', t)
    t = t.translate(URDU_DIGITS).translate(URDU_PUNCT)
    t = re.sub(r'(?<!‘)‘(?!‘)', '،', t)          # InPage single-quote comma -> Urdu comma
    t = t.replace(' ،', '،')
    return t


_MAQSURA = re.compile('([\u064E\u0670\u064B])\u06CC(?=[\u064E-\u0652\u0670]*(?:$|[^\u0621-\u06D3]))')
_MAQSURA2 = re.compile('([\\u0670\\u064B])\\u064A(?=[\\u064E-\\u0652\\u0670]*(?:$|[^\\u0621-\\u06D3]))')
def norm_ar(t):
    # final Farsi-yeh after fatha / standing alif / tanween = alif maqsura (dotless): عَلٰى بَلٰى سُدًى
    t = _MAQSURA.sub('\\1\u0649', t)
    t = _MAQSURA2.sub('\\1\u0649', t)
    return t.translate(AR_FIX).translate(URDU_DIGITS).translate(URDU_PUNCT)


_NEUTRAL = re.compile(r'([—–\-:/"«»\[\]()!?.+=|×…]|’’|‘‘|[۰-۹]+)')
def rlm(t):
    return _NEUTRAL.sub(lambda m: RLM + m.group(1) + RLM, t)


def split_cov(text, font):
    """Split into (font, text) pieces by glyph coverage; combining marks stay
    with their base letter."""
    other = AR if font == UR else UR
    out = []
    for ch in text:
        f = font
        if ord(ch) not in CMAP[font] and unicodedata.category(ch) != 'Mn' and ch not in ' \u200f\u00a0':
            if ord(ch) in CMAP[other]:
                f = other
        if out and (out[-1][0] == f or unicodedata.category(ch) == 'Mn' or ch in ' \u200f'):
            out[-1][1] += ch
        else:
            out.append([f, ch])
    return out


def parse_rich(s):
    """'urdu {arabic} **bold** ...' -> [(text, is_ar, bold)]"""
    out = []
    for part in re.split(r'(\{[^}]*\}|\*\*[^*]*\*\*)', s):
        if not part:
            continue
        if part.startswith('{'):
            out.append((part[1:-1], True, False))
        elif part.startswith('**'):
            out.append((part[2:-2], False, True))
        else:
            out.append((part, False, False))
    return out


def rpr(font, sz, color, bold=False):
    lang = 'ar-SA' if font == AR else 'ur-PK'
    b = ' b="1"' if bold else ''
    return (f'<a:rPr lang="{lang}" sz="{int(sz*100)}"{b} dirty="0"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'<a:latin typeface="{font}" charset="0"/><a:ea typeface="{font}" charset="0"/><a:cs typeface="{font}" charset="0"/></a:rPr>')


def runs_xml(s, size, color, base_font=UR, bold=False, ar_scale=1.12, ar_color=None):
    """Rich string -> <a:r> elements. [[word]] (whole words, also inside {arabic}) is shown in the key-word colour."""
    xml = []
    parts = [(piece, is_ar, b, k % 2 == 1) for text, is_ar, b in parse_rich(s)
             for k, piece in enumerate(re.split(r'\[\[(.*?)\]\]', text)) if piece]
    for text, is_ar, b, key in parts:
        if base_font == AR and not is_ar:
            is_ar = True
        if is_ar:
            font, sz, t = AR, (size if base_font == AR else size * ar_scale), norm_ar(text)
            col = ar_color or color
        else:
            font, sz, t, col = UR, size, rlm(norm_ur(text)), color
        if key:
            col = KEY
        for f, piece in split_cov(t, font):
            if f == UR and font == AR:
                piece = rlm(piece)
            xml.append(f'<a:r>{rpr(f, sz if f == font else (size if f == UR else size*ar_scale), col, bold or b)}'
                       f'<a:t>{escape(piece)}</a:t></a:r>')
    return ''.join(xml)


def para_xml(item, size, color, font, align, lnf, bullet=None, space_after=0, bold=False):
    if isinstance(item, dict):
        d = item
        s = d['text']; size = d.get('size', size); color = d.get('color', color)
        align = d.get('align', align); bullet = d.get('bullet', bullet); bold = d.get('bold', bold)
        font = d.get('font', font); space_after = d.get('after', space_after)
    else:
        s = item
    ln = int(size * (1.8 if font == AR else lnf) * 100)
    has_ar = font == AR or '{' in s
    if has_ar and font == UR:
        ln = int(size * max(lnf, 1.95) * 100)
    if isinstance(item, dict) and item.get('ln'):      # explicit line-spacing factor (compact tables)
        ln = int(size * item['ln'] * 100)
    algn = {'r': 'r', 'c': 'ctr', 'l': 'l', 'j': 'just'}[align]
    if bullet:
        ind = int(size * 1.35 * 12700)
        bu = (f'<a:buClr><a:srgbClr val="{GOLD}"/></a:buClr><a:buSzPct val="70000"/>'
              f'<a:buFont typeface="Wingdings" pitchFamily="2" charset="2"/><a:buChar char="{bullet}"/>')
        pp = f'<a:pPr marL="{ind}" indent="-{ind}" algn="{algn}" rtl="1">'
    else:
        bu = '<a:buNone/>'
        pp = f'<a:pPr marL="0" indent="0" algn="{algn}" rtl="1">'
    sa = f'<a:spcAft><a:spcPts val="{int(space_after*100)}"/></a:spcAft>' if space_after else ''
    end = (f'<a:endParaRPr lang="ur-PK" sz="{int(size*100)}" dirty="0"><a:latin typeface="{font}" charset="0"/>'
           f'<a:ea typeface="{font}" charset="0"/><a:cs typeface="{font}" charset="0"/></a:endParaRPr>')
    return (f'<a:p>{pp}<a:lnSpc><a:spcPts val="{ln}"/></a:lnSpc>{sa}{bu}</a:pPr>'
            f'{runs_xml(s, size, color, font, bold)}{end}</a:p>')


def E(v):
    return int(round(v * EMU))


FIT = {}     # shape name -> font scale, filled from fit.json by build.py


# ---------------------------------------------------------------- slide
class Slide:
    def __init__(self, deck, bg='content', section=''):
        self.deck, self.bg, self.section = deck, bg, section
        self.shapes, self.groups = [], []
        self.nid = 2
        self._cur = None
        self._delay = 0
        self.auto = False
        self._cover = None
        self.num = len(deck.slides) + 1
        deck.slides.append(self)

    # -- animation grouping
    def click(self, kind='up', auto=False):
        """start a new click. kind: up, fade, zoom, wipe (from the right), wipeL (from the left), grow (upwards),
        drop (downwards). auto=True (first group of a slide only): plays by itself when the slide opens"""
        self._cur = (kind, [])
        self.groups.append(self._cur)
        self._delay = 0
        if auto and len(self.groups) == 1:
            self.auto = True
        return self

    def then(self, kind='fade', gap=350):
        """within the same click: what follows appears `gap` ms after the previous part"""
        if self._cur is not None:
            self._delay += gap
            self._cur = (kind, self._cur[1])
        return self

    def nogroup(self):
        self._cur = None

    def _add(self, xml):
        i = self.nid; self.nid += 1
        self.shapes.append(xml.replace('@ID@', str(i)).replace('@NM@', f's{self.num}_{i}'))
        if self._cur is not None:
            self._cur[1].append((i, self._cur[0], self._delay))
        return i

    # -- primitives
    def box(self, x, y, w, h, fill=WHITE, alpha=92, line=GOLD, lw=1.0, geom='roundRect', adj=3500, rot=0, dash=None,
            avs=None):
        """avs: {'adj1': 50000, ...} for shapes other than roundRect"""
        av = ''.join(f'<a:gd name="{k}" fmla="val {int(v)}"/>' for k, v in avs.items()) if avs else f'<a:gd name="adj" fmla="val {adj}"/>' if geom == 'roundRect' else ''
        fl = (f'<a:solidFill><a:srgbClr val="{fill}">' + (f'<a:alpha val="{alpha*1000}"/>' if alpha < 100 else '') +
              '</a:srgbClr></a:solidFill>') if fill else '<a:noFill/>'
        ds = f'<a:prstDash val="{dash}"/>' if dash else '<a:prstDash val="solid"/>'
        ln = f'<a:ln w="{int(lw*12700)}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill>{ds}</a:ln>' if line else '<a:ln><a:noFill/></a:ln>'
        r = f' rot="{int(rot*60000)}"' if rot else ''
        return self._add(f'<p:sp><p:nvSpPr><p:cNvPr id="@ID@" name="@NM@"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>'
                         f'<a:xfrm{r}><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>'
                         f'<a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>{fl}{ln}</p:spPr>'
                         f'<p:txBody><a:bodyPr rtlCol="1"/><a:lstStyle/><a:p><a:endParaRPr lang="ur-PK"/></a:p></p:txBody></p:sp>')

    def free(self, x, y, w, h, path, fill=GREEN, alpha=100, line=None, lw=1.0):
        """free shape. path: 'M x y L x y C x1 y1 x2 y2 x y Z' in units of 0..1000 of the box"""
        out, tok = [], path.split()
        i = 0
        pt = lambda k: f'<a:pt x="{int(float(tok[k]))}" y="{int(float(tok[k + 1]))}"/>'
        while i < len(tok):
            c = tok[i]
            if c == 'M':
                out.append(f'<a:moveTo>{pt(i + 1)}</a:moveTo>'); i += 3
            elif c == 'L':
                out.append(f'<a:lnTo>{pt(i + 1)}</a:lnTo>'); i += 3
            elif c == 'C':
                out.append(f'<a:cubicBezTo>{pt(i + 1)}{pt(i + 3)}{pt(i + 5)}</a:cubicBezTo>'); i += 7
            elif c == 'Z':
                out.append('<a:close/>'); i += 1
            else:
                raise ValueError(c)
        fl = (f'<a:solidFill><a:srgbClr val="{fill}">' + (f'<a:alpha val="{alpha*1000}"/>' if alpha < 100 else '') +
              '</a:srgbClr></a:solidFill>') if fill else '<a:noFill/>'
        ln = (f'<a:ln w="{int(lw*12700)}" cap="rnd"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill><a:round/></a:ln>'
              if line else '<a:ln><a:noFill/></a:ln>')
        nofill = '' if fill else ' fill="none"'
        return self._add(f'<p:sp><p:nvSpPr><p:cNvPr id="@ID@" name="@NM@"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>'
                         f'<a:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>'
                         f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst>'
                         f'<a:path w="1000" h="1000"{nofill}>{"".join(out)}</a:path></a:pathLst></a:custGeom>{fl}{ln}</p:spPr>'
                         f'<p:txBody><a:bodyPr rtlCol="1"/><a:lstStyle/><a:p><a:endParaRPr lang="ur-PK"/></a:p></p:txBody></p:sp>')

    def line(self, x1, y1, x2, y2, color=GOLD, lw=1.5, dash=None, head=None):
        x, y, w, h = min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)
        flip = (' flipH="1"' if x2 < x1 else '') + (' flipV="1"' if y2 < y1 else '')
        ds = f'<a:prstDash val="{dash}"/>' if dash else ''
        he = f'<a:tailEnd type="{head}" w="med" len="med"/>' if head else ''
        return self._add(f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="@ID@" name="@NM@"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr>'
                         f'<a:xfrm{flip}><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>'
                         f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="{int(lw*12700)}"><a:solidFill>'
                         f'<a:srgbClr val="{color}"/></a:solidFill>{ds}{he}</a:ln></p:spPr></p:cxnSp>')

    def text(self, x, y, w, h, paras, size=28, color=TEXT, font=UR, align='r', anchor='ctr', lnf=1.9,
             bullet=None, after=0, bold=False):
        if isinstance(paras, str):
            paras = [paras]
        k = FIT.get(f's{self.num}_{self.nid}', 1.0)      # shrink factor found by the fit pass
        if k != 1.0:
            size, after = size * k, after * k
            paras = [dict(p, size=p['size'] * k) if isinstance(p, dict) and 'size' in p else p for p in paras]
        body = ''.join(para_xml(p, size, color, font, align, lnf, bullet, after, bold) for p in paras)
        an = {'t': 't', 'c': 'ctr', 'ctr': 'ctr', 'b': 'b'}[anchor]
        lift = getattr(self, 'lift', 0)      # Nastaleeq sits low in its line: inches to raise the text per point of size
        if lift and an == 'ctr':
            y -= lift * max(p.get('size', size) if isinstance(p, dict) else size for p in paras)
        return self._add(f'<p:sp><p:nvSpPr><p:cNvPr id="@ID@" name="@NM@"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>'
                         f'<a:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>'
                         f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
                         f'<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="1" anchor="{an}"><a:noAutofit/></a:bodyPr>'
                         f'<a:lstStyle/>{body}</p:txBody></p:sp>')

    def circle_num(self, x, y, d, n, size=None):
        self.box(x, y, d, d, fill=GOLD, alpha=100, line=GREEN, lw=1, geom='ellipse')
        self.text(x, y, d, d, str(n), size=size or round(d * 36), color=WHITE, align='c')

    def arrow_left(self, x, y, s=0.32, color=GOLD):
        """small solid triangle pointing left (reading direction of RTL flow)"""
        return self.box(x, y, s, s, fill=color, alpha=100, line=None, geom='triangle', rot=270)

    def arrow_down(self, x, y, s=0.3, color=GOLD):
        return self.box(x, y, s, s, fill=color, alpha=100, line=None, geom='triangle', rot=180)

    def table(self, x, y, w, col_w, rows, header=True, size=26, ar_cols=(), row_h=0.72, head_size=None,
              ar_size=None, align='r', lnf=None, pad=0.05):
        # lnf: compact line spacing for single-phrase cells; pad: top/bottom cell margin (inches)
        """RTL table: the first column in col_w/rows is the rightmost one."""
        k = FIT.get(f's{self.num}_{self.nid}', 1.0)
        size, head_size = size * k, (head_size or size) * k
        ar_size = ar_size * k if ar_size else None
        grid =''.join(f'<a:gridCol w="{E(cw)}"/>' for cw in col_w)
        trs = []
        for ri, row in enumerate(rows):
            tcs = []
            for ci, cell in enumerate(row):
                hd = header and ri == 0
                fill = GOLD if hd else (ROW1 if ri % 2 else ROW2)
                is_ar = (ci in ar_cols) and not hd
                sz = (head_size or size) if hd else ((ar_size or size + 2) if is_ar else size)
                col = WHITE if hd else (GREEN if ci == 0 else TEXT)
                txt = '{' + cell + '}' if is_ar and not cell.startswith('{') else cell
                item = {'text': txt, 'ln': lnf} if lnf else txt
                p = para_xml(item, sz, col, UR, 'c' if hd else align, 1.8, bold=hd)
                b = ''.join(f'<a:{s} w="9525"><a:solidFill><a:srgbClr val="{BEIGE}"/></a:solidFill></a:{s}>'
                            for s in ('lnL', 'lnR', 'lnT', 'lnB'))
                tcs.append(f'<a:tc><a:txBody><a:bodyPr/><a:lstStyle/>{p}</a:txBody><a:tcPr marL="64008" marR="64008" '
                           f'marT="{E(pad)}" marB="{E(pad)}" anchor="ctr">{b}<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill></a:tcPr></a:tc>')
            trs.append(f'<a:tr h="{E(row_h)}">{"".join(tcs)}</a:tr>')
        h = row_h * len(rows)
        return self._add(f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="@ID@" name="@NM@"/><p:cNvGraphicFramePr>'
                         f'<a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
                         f'<p:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></p:xfrm><a:graphic>'
                         f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table"><a:tbl><a:tblPr rtl="1"/>'
                         f'<a:tblGrid>{grid}</a:tblGrid>{"".join(trs)}</a:tbl></a:graphicData></a:graphic></p:graphicFrame>')

    def placeholder(self, x, y, w, h, label):
        """Picture slot: dashed frame with a description of the picture to add."""
        self.box(x, y, w, h, fill='F4F1E6', alpha=95, line=GOLD, lw=1.25, dash='dash', adj=2500)
        self.text(x + 0.2, y + h / 2 - 0.55, w - 0.4, 0.45, 'تصویر', size=20, color=GOLD, align='c')
        self.text(x + 0.25, y + h / 2 - 0.05, w - 0.5, 0.9, label, size=20, color=MUTED, align='c', lnf=1.7)

    def cover(self, key, what):
        """picture that fills the screen when the slide opens; the first click fades it out and the content begins.
        Until pictures.py puts a picture in it, the slot waits beside the slide (seen while editing, not in the show)"""
        self._cover = (key, what)

    # -- serialisation
    def xml(self):
        foot, cid = '', None
        anim = getattr(self.deck, 'animate', True)
        if self._cover and anim:
            keep, self._cur, lift, self.lift = self._cur, None, getattr(self, 'lift', 0), 0
            cid = self.text(13.7, 0.4, 4.8, 2.7, ['تصویر: ' + self._cover[1]], size=32, color='0E2A1E', align='c', lnf=1.7)
            self._cur, self.lift = keep, lift
            foot = slot(self.shapes.pop(), 'cover:' + self._cover[0], self._cover[1])
            self.nid -= 1
        tim = timing(self.groups, self.auto, cid) if anim else ''
        trans = '<p:transition spd="slow"><p:push dir="u"/></p:transition>' if anim else ''
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                f'<p:cSld name="Slide {self.num}"><p:bg><p:bgPr><a:blipFill dpi="0" rotWithShape="1"><a:blip r:embed="rId2"/>'
                '<a:srcRect/><a:stretch><a:fillRect/></a:stretch></a:blipFill><a:effectLst/></p:bgPr></p:bg>'
                '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr>'
                '<a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm>'
                f'</p:grpSpPr>{"".join(self.shapes)}{foot}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
                f'{trans}{tim}</p:sld>')


def slot(xml, name, what):
    """turn a text box into a named picture slot"""
    xml = re.sub(r'name="[^"]*"', f'name="{name}" descr="{escape(what)}"', xml, count=1)
    return xml.replace('<a:noFill/></p:spPr>', '<a:solidFill><a:srgbClr val="FFF3CC"/></a:solidFill><a:ln w="25400"><a:solidFill>'
                       '<a:srgbClr val="5C4308"/></a:solidFill><a:prstDash val="dash"/></a:ln></p:spPr>', 1)


_WIPE = {'wipe': (2, 'right'), 'wipeL': (8, 'left'), 'grow': (4, 'down'), 'drop': (1, 'up')}


def _eff(cid, kind, spid, node, delay=0):
    sub = 0
    vis = (f'<p:set><p:cBhvr><p:cTn id="{cid+1}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
           f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
           f'</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>')
    if kind == 'up':
        body = (vis + f'<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="{cid+2}" dur="700" fill="hold"/>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr>'
                f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_y+.04"/></p:val></p:tav><p:tav tm="100000"><p:val>'
                f'<p:strVal val="#ppt_y"/></p:val></p:tav></p:tavLst></p:anim><p:animEffect transition="in" filter="fade">'
                f'<p:cBhvr><p:cTn id="{cid+3}" dur="700"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>')
        pid, used = 42, 4
    elif kind in _WIPE:
        sub, side = _WIPE[kind]
        body = (vis + f'<p:animEffect transition="in" filter="wipe({side})"><p:cBhvr><p:cTn id="{cid+2}" dur="600"/>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>')
        pid, used = 22, 3
    elif kind == 'zoom':
        grow = ''.join(f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{cid+2+k}" dur="500" fill="hold"/><p:tgtEl>'
                       f'<p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>{a}</p:attrName></p:attrNameLst></p:cBhvr>'
                       f'<p:tavLst><p:tav tm="0"><p:val><p:fltVal val="0"/></p:val></p:tav><p:tav tm="100000"><p:val>'
                       f'<p:strVal val="#{a}"/></p:val></p:tav></p:tavLst></p:anim>' for k, a in enumerate(('ppt_w', 'ppt_h')))
        body = (vis + grow + f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{cid+4}" dur="500"/>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>')
        pid, sub, used = 53, 16, 5
    else:
        body = (vis + f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{cid+2}" dur="450"/>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>')
        pid, used = 10, 3
    return (f'<p:par><p:cTn id="{cid}" presetID="{pid}" presetClass="entr" presetSubtype="{sub}" fill="hold" nodeType="{node}">'
            f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>{body}</p:childTnLst></p:cTn></p:par>'), used


def _exit(cid, spid):
    tgt = f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
    return (f'<p:par><p:cTn id="{cid}" presetID="10" presetClass="exit" presetSubtype="0" fill="hold" nodeType="clickEffect">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:animEffect transition="out" filter="fade"><p:cBhvr>'
            f'<p:cTn id="{cid+1}" dur="700"/>{tgt}</p:cBhvr></p:animEffect><p:set><p:cBhvr><p:cTn id="{cid+2}" dur="1" fill="hold">'
            f'<p:stCondLst><p:cond delay="699"/></p:stCondLst></p:cTn>{tgt}<p:attrNameLst><p:attrName>style.visibility</p:attrName>'
            f'</p:attrNameLst></p:cBhvr><p:to><p:strVal val="hidden"/></p:to></p:set></p:childTnLst></p:cTn></p:par>'), 3


def timing(groups, auto=False, cover=None):
    """cover: id of a picture that covers the slide; it leaves with the first click, together with the first group"""
    groups = [g for g in groups if g[1]] or ([('fade', [])] if cover else [])
    auto = auto and not cover
    if not groups:
        return ''
    cid = 3
    clicks = []
    for g, (_, ids) in enumerate(groups):
        first = auto and g == 0
        begin = '<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>' if first else ''
        outer, inner = cid, cid + 1
        cid += 2
        effs = []
        lead = cover is not None and g == 0
        if lead:
            x, used = _exit(cid, cover)
            effs.append(x); cid += used
            ids = [(i, kd, dl + 500) for i, kd, dl in ids]
        for k, (spid, kind, delay) in enumerate(ids):
            x, used = _eff(cid, kind, spid, ('afterEffect' if first else 'clickEffect') if k == 0 and not lead else 'withEffect', delay)
            effs.append(x); cid += used
        clicks.append(f'<p:par><p:cTn id="{outer}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>{begin}</p:stCondLst><p:childTnLst>'
                      f'<p:par><p:cTn id="{inner}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
                      f'{"".join(effs)}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
            f'{"".join(clicks)}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/>'
            '</p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl>'
            '</p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')


# ---------------------------------------------------------------- deck / package
class Deck:
    def __init__(self, ref, animate=True, bg=None):
        # bg: {'content': path of a picture} replaces a background of the theme
        # animate=False -> mudarris (reading) deck: no click animations, no transitions
        self.ref = ref
        self.animate = animate
        self.slides = []
        self.bg = bg or {}

    def save(self, out):
        zin = zipfile.ZipFile(self.ref)
        keep = [n for n in zin.namelist() if not (n.startswith('ppt/slides/') or n.startswith('ppt/notesSlides/')
                or n.startswith('ppt/media/') or n in ('[Content_Types].xml', 'ppt/presentation.xml',
                'ppt/_rels/presentation.xml.rels', 'docProps/app.xml'))]
        if os.path.exists(out):
            os.remove(out)
        z = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED)
        for n in keep:
            z.writestr(n, zin.read(n))
        for img in set(BG.values()):
            own = next((p for k, p in self.bg.items() if BG[k] == img), None)
            z.writestr('ppt/media/' + img, open(own, 'rb').read() if own else zin.read('ppt/media/' + img))
        ct = zin.read('[Content_Types].xml').decode()
        ct = re.sub(r'<Override PartName="/ppt/(slides|notesSlides)/[^>]*/>', '', ct)
        ct = ct.replace('</Types>', ''.join(
            f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
            for i in range(1, len(self.slides) + 1)) + '</Types>')
        z.writestr('[Content_Types].xml', ct)
        rels = zin.read('ppt/_rels/presentation.xml.rels').decode()
        rels = re.sub(r'<Relationship [^>]*Target="slides/slide\d+\.xml"/>', '', rels)
        rels = rels.replace('</Relationships>', ''.join(
            f'<Relationship Id="rId{1000+i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
            for i in range(1, len(self.slides) + 1)) + '</Relationships>')
        z.writestr('ppt/_rels/presentation.xml.rels', rels)
        pres = zin.read('ppt/presentation.xml').decode()
        pres = re.sub(r'<p:sldIdLst>.*?</p:sldIdLst>', '<p:sldIdLst>' + ''.join(
            f'<p:sldId id="{255+i}" r:id="rId{1000+i}"/>' for i in range(1, len(self.slides) + 1)) + '</p:sldIdLst>', pres, flags=re.S)
        z.writestr('ppt/presentation.xml', pres)
        z.writestr('docProps/app.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
                   f'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Application>Microsoft Office PowerPoint</Application><PresentationFormat>Widescreen</PresentationFormat><Slides>{len(self.slides)}</Slides></Properties>')
        for i, s in enumerate(self.slides, 1):
            z.writestr(f'ppt/slides/slide{i}.xml', s.xml())
            z.writestr(f'ppt/slides/_rels/slide{i}.xml.rels',
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                       '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
                       f'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{BG[s.bg]}"/></Relationships>')
        z.close()
