"""Change only some slides of a finished deck; every other slide stays exactly as it is in the file,
including what the user edited by hand in PowerPoint.
usage: python amend.py deck.pptx new_build.pptx [--slides 8,22] [--add 12] [--drop 30]
  new_build.pptx  a fresh build of the same lesson script (the changed slides are taken from it)
  --slides        slides to replace, with their speaker notes (numbers as in the new build)
  --add           slides that are new in the new build
  --drop          slides to remove (numbers as in the old deck)
On untouched slides only the page number and the time cue in the notes are updated.
The deck must be closed in PowerPoint. The version before the change is kept in the lesson's _archive."""
import argparse, hashlib, os, posixpath, re, shutil, sys, zipfile

T = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
CT = 'application/vnd.openxmlformats-officedocument.presentationml.'
PRES, PRELS, CTYPES = 'ppt/presentation.xml', 'ppt/_rels/presentation.xml.rels', '[Content_Types].xml'
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'


def load(path):
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist()}


def rels_name(part):
    return posixpath.join(posixpath.dirname(part), '_rels', posixpath.basename(part) + '.rels')


def rels(p, part):
    """[(id, short type, absolute target)]"""
    out = []
    for m in re.findall(r'<Relationship\b[^>]*>', p.get(rels_name(part), b'').decode()):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m))
        t = a['Target']
        if a.get('TargetMode') != 'External':
            t = t[1:] if t.startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(part), t))
        out.append((a['Id'], a['Type'].rsplit('/', 1)[-1], t))
    return out


def target(p, part, kind):
    return next((t for _, k, t in rels(p, part) if k == kind), None)


def order(p):
    """[(sldId, slide part)] in showing order"""
    by = {i: t for i, _, t in rels(p, PRES)}
    out = []
    for m in re.findall(r'<p:sldId\b[^>]*>', p[PRES].decode()):
        out.append((re.search(r'\bid="(\d+)"', m)[1], by[re.search(r'r:id="([^"]+)"', m)[1]]))
    return out


def text(xml):
    return re.sub('[\u200e\u200f\\s]', '', ''.join(re.findall(r'<a:t>([^<]*)</a:t>', xml.decode())))


def body(xml):
    """slide text without the page number"""
    return text(FOOT.sub('', xml.decode()).encode())


def note_body(p, part):
    """speaker notes without the time cue"""
    n = target(p, part, 'notesSlide')
    return text(re.sub(r'<a:p>(?:(?!</a:p>).)*?</a:p>', lambda m: '' if 'ابتک' in text(m[0].encode()) else m[0],
                       p[n].decode(), flags=re.S).encode()) if n else ''


FOOT = re.compile(r'<p:sp>(?:(?!</p:sp>).)*?<a:off x="566928" y="6272784"/>.*?</p:sp>', re.S)
CUE = re.compile(r'<a:p>(?:(?!</a:p>).)*?</a:p>', re.S)


def free(p, pattern):
    k = 1
    while pattern % k in p:
        k += 1
    return pattern % k


def ctype(p, part, kind):
    x = p[CTYPES].decode()
    if f'"/{part}"' not in x:
        p[CTYPES] = x.replace('</Types>', f'<Override PartName="/{part}" ContentType="{CT}{kind}+xml"/></Types>').encode()


def put(old, part, new, src):
    """write slide `src` of the new build into `part` of the old deck, notes included"""
    layout = target(old, part, 'slideLayout') or target(old, order(old)[0][1], 'slideLayout')
    notes = target(old, part, 'notesSlide') or free(old, 'ppt/notesSlides/notesSlide%d.xml')
    pics = []                                     # background and pictures: (relationship id, media part in the old deck)
    for rid, kind, t in rels(new, src):
        if kind != 'image':
            continue
        h, ext = hashlib.md5(new[t]).digest(), posixpath.splitext(t)[1]
        media = next((n for n, b in old.items() if n.startswith('ppt/media/') and hashlib.md5(b).digest() == h), None)
        if media is None:
            media = free(old, 'ppt/media/kit%d' + ext)
            old[media] = new[t]
        if f'Extension="{ext[1:]}"' not in old[CTYPES].decode():
            old[CTYPES] = re.sub(r'(<Types[^>]*>)', rf'\1<Default Extension="{ext[1:]}" ContentType="image/{ext[1:].replace("jpg", "jpeg")}"/>',
                                 old[CTYPES].decode(), count=1).encode()
        pics.append((rid, media))
    old[part] = new[src]
    ctype(old, part, 'slide')
    up = lambda t: '../' + t[len('ppt/'):]
    old[rels_name(part)] = (HEAD + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{T}slideLayout" Target="{up(layout)}"/>'
        + ''.join(f'<Relationship Id="{i}" Type="{T}image" Target="{up(m)}"/>' for i, m in pics) +
        f'<Relationship Id="rId9" Type="{T}notesSlide" Target="{up(notes)}"/></Relationships>').encode()
    master = target(old, PRES, 'notesMaster') or 'ppt/notesMasters/notesMaster1.xml'
    old[notes] = new[target(new, src, 'notesSlide')]
    ctype(old, notes, 'notesSlide')
    old[rels_name(notes)] = (HEAD + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{T}notesMaster" Target="{up(master)}"/>'
        f'<Relationship Id="rId2" Type="{T}slide" Target="{up(part)}"/></Relationships>').encode()


def drop(old, sid, part):
    rid = next(i for i, k, t in rels(old, PRES) if t == part)
    x = old[PRES].decode()
    x = re.sub(rf'<p:sldId\b[^>]*r:id="{rid}"[^>]*?(/>|>.*?</p:sldId>)', '', x, flags=re.S)
    old[PRES] = re.sub(rf'<p14:sldId\b[^>]*\bid="{sid}"[^>]*/>', '', x).encode()
    old[PRELS] = re.sub(rf'<Relationship\b[^>]*\bId="{rid}"[^>]*/>', '', old[PRELS].decode()).encode()
    for n in (part, target(old, part, 'notesSlide')):
        if n:
            old[CTYPES] = re.sub(rf'<Override\b[^>]*"/{re.escape(n)}"[^>]*/>', '', old[CTYPES].decode()).encode()
            old.pop(rels_name(n), None), old.pop(n, None)


def add(old, pos):
    """make an empty place for a slide at position pos (1-based); returns its part name"""
    seq = order(old)
    part = free(old, 'ppt/slides/slide%d.xml')
    old[part] = b''
    sid = max([int(i) for i, _ in seq] + [255]) + 1
    rid = 'rIdA%d' % sid
    old[PRELS] = old[PRELS].decode().replace('</Relationships>',
        f'<Relationship Id="{rid}" Type="{T}slide" Target="slides/{posixpath.basename(part)}"/></Relationships>').encode()
    x = old[PRES].decode()
    tag = f'<p:sldId id="{sid}" r:id="{rid}"/>'
    if pos == 1:
        x = x.replace('<p:sldIdLst>', '<p:sldIdLst>' + tag, 1)
        x = re.sub(r'(<p14:sldIdLst>)', rf'\1<p14:sldId id="{sid}"/>', x, count=1)
    else:
        prev = seq[pos - 2][0]
        x = re.sub(rf'(<p:sldId\b[^>]*\bid="{prev}"[^>]*?/>)', lambda m: m[1] + tag, x, count=1)
        x = re.sub(rf'(<p14:sldId\b[^>]*\bid="{prev}"[^>]*/>)', rf'\1<p14:sldId id="{sid}"/>', x, count=1)
    old[PRES] = x.encode()
    return part


def sync(old, part, new, src):
    """page number and time cue of an untouched slide"""
    f = FOOT.search(new[src].decode())
    x = old[part].decode()
    g = FOOT.search(x)
    if f and g and text(f[0].encode()) != text(g[0].encode()):
        num = ''.join(re.findall('[۰-۹]', text(f[0].encode())))
        sp = re.sub(r'<a:t>[^<]*</a:t>', '<a:t></a:t>', g[0])
        sp = sp.replace('<a:t></a:t>', f'<a:t>\u200f{num}\u200f</a:t>', 1)
        old[part] = x.replace(g[0], sp, 1).encode()
    a, b = target(old, part, 'notesSlide'), target(new, src, 'notesSlide')
    if a and b:
        ox, nx = old[a].decode(), new[b].decode()
        cues = [[m[0] for m in CUE.finditer(t) if 'ابتک' in text(m[0].encode())][:1] for t in (ox, nx)]
        if cues[0] and cues[1]:
            old[a] = ox.replace(cues[0][0], cues[1][0], 1).encode()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('deck'); p.add_argument('new')
    for k in ('slides', 'add', 'drop'):
        p.add_argument('--' + k, default='', type=lambda s: sorted({int(n) for n in s.split(',') if n.strip()}))
    a = p.parse_args()
    a.slides, a.add, a.drop = (v or [] for v in (a.slides, a.add, a.drop))
    old, new = load(a.deck), load(a.new)
    seq = order(old)
    bad = [n for n in a.drop if not 1 <= n <= len(seq)]
    if bad:
        sys.exit(f'no such slide in the old deck: {bad}')
    for n in a.drop:
        drop(old, *seq[n - 1])
    fresh = {n: add(old, n) for n in a.add}
    seq, src = [s for _, s in order(old)], [s for _, s in order(new)]
    if len(seq) != len(src):
        sys.exit(f'nothing changed: the deck would have {len(seq)} slides but the new build has {len(src)}; check --add / --drop')
    bad = [n for n in a.slides if not 1 <= n <= len(src)]
    if bad:
        sys.exit(f'nothing changed: no such slide: {bad}')
    differ = []
    for i, (o, s) in enumerate(zip(seq, src), 1):
        if i in a.slides or i in fresh:
            put(old, o, new, s)
        else:
            if body(old[o]) != body(new[s]) or note_body(old, o) != note_body(new, s):
                differ.append(i)
            sync(old, o, new, s)
    tmp = a.deck + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr(CTYPES, old.pop(CTYPES))
        for n, b in old.items():
            z.writestr(n, b)
    arch = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(a.deck)), '..', '_archive'))
    keep = os.path.join(arch if os.path.isdir(arch) else os.path.dirname(os.path.abspath(a.deck)),
                        os.path.splitext(os.path.basename(a.deck))[0] + '_previous.pptx')
    k = 1
    while os.path.exists(keep):                    # an earlier version in the archive is never overwritten
        k += 1
        keep = re.sub(r'_previous\d*\.pptx$', f'_previous{k}.pptx', keep)
    shutil.copy2(a.deck, keep)
    try:
        os.replace(tmp, a.deck)
    except PermissionError:
        os.remove(tmp)
        sys.exit('nothing changed: the deck is open in PowerPoint; close it and run again')
    print(f'replaced {a.slides}, added {a.add}, removed {a.drop}; {len(src)} slides; previous version: {keep}')
    if differ:
        print(f'left as they are in the deck although the script differs (slide text or notes): {differ}')


if __name__ == '__main__':
    main()
