"""Put pictures into the picture slots of a deck; nothing else on the slides is touched.
usage: python pictures.py deck.pptx <folder with pictures>      (without a folder: list the slots)
A slot takes its picture by name: slot 'horse' <- horse.png / .jpg / .jpeg / .webp. To change a picture, replace the file and run again.
  cover:<name>  fills the whole screen when the slide opens and leaves with the first click
  pic:<name>    stays in its place on the slide, cropped to the frame
  fit:<name>    stays, shown whole (for drawings with a clear background)
The deck must be closed in PowerPoint."""
import io, os, re, sys, zipfile
from PIL import Image, ImageOps

SP = re.compile(r'<p:sp>(?:(?!</p:sp>).)*?</p:sp>', re.S)
NAME = re.compile(r'<p:cNvPr id="\d+" name="(cover|pic|fit):([\w-]+)"')
SW, SH = 12192000, 6858000
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image'


def find(folder, key):
    for ext in ('.png', '.jpg', '.jpeg', '.webp'):
        f = os.path.join(folder, key + ext)
        if os.path.isfile(f):
            return f


def prepare(path, clear):
    im = ImageOps.exif_transpose(Image.open(path))
    im.thumbnail((1920, 1920), Image.LANCZOS)
    b = io.BytesIO()
    if clear:
        im.convert('RGBA').save(b, 'PNG', optimize=True)
        return b.getvalue(), 'png', im.size
    im.convert('RGB').save(b, 'JPEG', quality=86)
    return b.getvalue(), 'jpeg', im.size


def main(deck, folder=None):
    z = zipfile.ZipFile(deck)
    parts = {n: z.read(n) for n in z.namelist()}
    z.close()
    done, missing = [], []
    slides = sorted((n for n in parts if re.match(r'ppt/slides/slide\d+\.xml$', n)), key=lambda n: int(re.findall(r'\d+', n)[0]))
    pres, prel = parts['ppt/presentation.xml'].decode(), parts['ppt/_rels/presentation.xml.rels'].decode()
    order = {}
    for i, rid in enumerate(re.findall(r'<p:sldId\b[^>]*r:id="([^"]+)"', pres), 1):
        rel = next(r for r in re.findall(r'<Relationship\b[^>]*>', prel) if f'Id="{rid}"' in r)
        order['ppt/' + re.search(r'Target="/?(?:ppt/)?([^"]+)"', rel)[1]] = i
    for n in slides:
        x = parts[n].decode()
        rn = 'ppt/slides/_rels/' + os.path.basename(n) + '.rels'

        def fill(m):
            sp = m[0]
            k = NAME.search(sp)
            if not k:
                return sp
            kind, key = k.groups()
            src = find(folder, key) if folder else None
            if not src:
                (missing if '<a:blip ' not in sp else done).append((order[n], kind, key))
                return sp
            data, ext, (w, h) = prepare(src, kind == 'fit')
            media = f'ppt/media/pic_{key}_{kind}.{ext}'
            parts[media] = data
            rid = 'rIdP_' + re.sub(r'\W', '_', key)
            r = re.sub(rf'<Relationship\b[^>]*Id="{rid}"[^>]*/>', '', parts[rn].decode())
            parts[rn] = r.replace('</Relationships>', f'<Relationship Id="{rid}" Type="{REL}" Target="../media/{os.path.basename(media)}"/></Relationships>').encode()
            if f'Extension="{ext}"' not in parts['[Content_Types].xml'].decode():
                parts['[Content_Types].xml'] = re.sub(r'(<Types[^>]*>)', rf'\1<Default Extension="{ext}" ContentType="image/{ext}"/>',
                                                      parts['[Content_Types].xml'].decode(), count=1).encode()
            first = '<a:blip ' not in sp
            if kind == 'cover' and first:
                sp = re.sub(r'<a:off [^>]*/><a:ext [^>]*/>', f'<a:off x="0" y="0"/><a:ext cx="{SW}" cy="{SH}"/>', sp, count=1)
            cw, ch = (int(v) for v in re.search(r'<a:ext cx="(\d+)" cy="(\d+)"', sp).groups())
            a, b = w / h, cw / ch
            if kind == 'fit':
                pad = lambda v: int(v * 50000)
                rect = (f'<a:fillRect l="{pad(1 - a / b)}" r="{pad(1 - a / b)}"/>' if a < b else
                        f'<a:fillRect t="{pad(1 - b / a)}" b="{pad(1 - b / a)}"/>')
                crop = '<a:srcRect/>'
            else:
                cut = int((1 - b / a if a > b else 1 - a / b) * 50000)
                crop = f'<a:srcRect l="{cut}" r="{cut}"/>' if a > b else f'<a:srcRect t="{cut}" b="{cut}"/>'
                rect = '<a:fillRect/>'
            blip = f'<a:blipFill rotWithShape="1"><a:blip r:embed="{rid}"/>{crop}<a:stretch>{rect}</a:stretch></a:blipFill>'
            line = '<a:ln w="19050"><a:solidFill><a:srgbClr val="5C4308"/></a:solidFill></a:ln>' if kind == 'pic' else '<a:ln><a:noFill/></a:ln>'
            sp = re.sub(r'(</a:prstGeom>).*?</p:spPr>', lambda q: q[1] + blip + line + '</p:spPr>', sp, count=1, flags=re.S)
            sp = re.sub(r'(<a:lstStyle/>).*?</p:txBody>', r'\1<a:p><a:endParaRPr lang="ur-PK"/></a:p></p:txBody>', sp, count=1, flags=re.S)
            done.append((order[n], kind, key))
            return sp
        parts[n] = SP.sub(fill, x).encode()
    if folder and done:
        tmp = deck + '.tmp'
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as out:
            out.writestr('[Content_Types].xml', parts.pop('[Content_Types].xml'))
            for n, b in parts.items():
                out.writestr(n, b)
        try:
            os.replace(tmp, deck)
        except PermissionError:
            os.remove(tmp)
            sys.exit('nothing changed: the deck is open in PowerPoint; close it and run again')
    print('with picture   :', ', '.join(f'{k} (slide {i})' for i, _, k in sorted(done)) or '-')
    print('still empty    :', ', '.join(f'{k} (slide {i})' for i, _, k in sorted(missing)) or '-')


if __name__ == '__main__':
    main(*sys.argv[1:3])
