"""Report any Latin letter, English digit or English punctuation left in a deck's text
(slides and speaker notes). Such characters break right-to-left Urdu/Arabic lines.
usage: python rtl_check.py deck.pptx      -> prints BAD|<part>|<char(s)>|<context>, exit 1 if any"""
import re, sys, zipfile
from xml.sax.saxutils import unescape

BAD = re.compile(r"[A-Za-z0-9,;?%.*]+")

def main(deck):
    z = zipfile.ZipFile(deck)
    n = 0
    for name in sorted(z.namelist()):
        if not re.match(r'ppt/(slides|notesSlides)/\w+\.xml$', name):
            continue
        x = z.read(name).decode('utf-8')
        for para in re.findall(r'<a:p>.*?</a:p>', x, flags=re.S):
            text = unescape(''.join(re.findall(r'<a:t>([^<]*)</a:t>', para)))
            for m in BAD.finditer(text):
                n += 1
                ctx = text[max(0, m.start() - 15): m.end() + 15].replace('\u200f', '')
                print(f'BAD|{name.split("/")[-1]}|{m.group()}|{ctx}')
    print(f'{n} problem(s)')
    return 1 if n else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
