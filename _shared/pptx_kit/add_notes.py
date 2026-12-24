"""Add speaker notes (Urdu pointers) to an existing deck without rebuilding its slides.
usage: python add_notes.py deck.pptx notes1.json [notes2.json ...]
Each JSON maps slide number -> list of pointers; Arabic inside {…} is set in Al_Mushaf.
Notes pages follow the reference deck: Jameel Noori Nastaleeq 18pt, right-aligned RTL."""
import sys, os, re, json, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import runs_xml, UR, TEXT, GOLD

NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
REL_NOTES = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide'
CT_NOTES = 'application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml'


def para(t):
    bu = (f'<a:buClr><a:srgbClr val="{GOLD}"/></a:buClr><a:buSzPct val="70000"/>'
          '<a:buFont typeface="Wingdings" pitchFamily="2" charset="2"/><a:buChar char="u"/>')
    return (f'<a:p><a:pPr marL="285750" indent="-285750" algn="r" rtl="1"><a:lnSpc><a:spcPts val="3420"/></a:lnSpc>'
            f'<a:spcAft><a:spcPts val="600"/></a:spcAft>{bu}</a:pPr>{runs_xml(t, 18, TEXT, ar_scale=1.1)}</a:p>')


def notes_xml(points):
    body = ''.join(para(p) for p in points)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<p:notes {NS}><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>'
            '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>'
            f'{body}</p:txBody></p:sp></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')


def main(deck, jsons):
    notes = {}
    for j in jsons:
        notes.update({int(k): v for k, v in json.load(open(j, encoding='utf-8')).items()})
    zin = zipfile.ZipFile(deck)
    names = zin.namelist()
    nslides = len([n for n in names if re.match(r'ppt/slides/slide\d+\.xml$', n)])
    tmp = deck + '.tmp'
    zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
    for it in zin.infolist():
        n = it.filename
        if n.startswith('ppt/notesSlides/'):
            continue                                   # replaced below
        d = zin.read(n)
        m = re.match(r'ppt/slides/_rels/slide(\d+)\.xml\.rels$', n)
        if m and int(m.group(1)) in notes:
            x = re.sub(r'<Relationship [^>]*notesSlide[^>]*/>', '', d.decode())
            x = x.replace('</Relationships>', f'<Relationship Id="rId9" Type="{REL_NOTES}" Target="../notesSlides/notesSlide{m.group(1)}.xml"/></Relationships>')
            d = x.encode()
        if n == '[Content_Types].xml':
            x = re.sub(r'<Override PartName="/ppt/notesSlides/[^>]*/>', '', d.decode())
            x = x.replace('</Types>', ''.join(f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="{CT_NOTES}"/>'
                                              for i in sorted(notes)) + '</Types>')
            d = x.encode()
        zout.writestr(it, d)
    for i, pts in sorted(notes.items()):
        if not 1 <= i <= nslides:
            raise SystemExit(f'slide {i} does not exist')
        zout.writestr(f'ppt/notesSlides/notesSlide{i}.xml', notes_xml(pts))
        zout.writestr(f'ppt/notesSlides/_rels/notesSlide{i}.xml.rels',
                      '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                      '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" Target="../notesMasters/notesMaster1.xml"/>'
                      f'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="../slides/slide{i}.xml"/></Relationships>')
    zout.close(); zin.close()
    os.replace(tmp, deck)
    print(f'notes added to {len(notes)} of {nslides} slides')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
