"""Copy the source pages of one Muntakhab Nisaab dars into a lesson folder.

usage:  python sources/get_dars.py <dars no.> [lesson folder]
        python sources/get_dars.py 8 muntakhab_nisaab/p2_04_surah_taghabun

Writes <lesson folder>/01_sources/<book id>_p<first>-<last>.pdf for the main text, the
Tadreesi Nukat pages and any extra sections listed in index.json. Without a folder it only
prints the dars and its pages. Run fetch_sources.py first. Needs PyMuPDF (pip install pymupdf).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(no, folder=None):
    sys.stdout.reconfigure(encoding='utf-8')
    idx = json.load(open(os.path.join(HERE, 'index.json'), encoding='utf-8'))
    books = {b['id']: b for b in json.load(open(os.path.join(HERE, 'sources.json'), encoding='utf-8'))['books']}
    d = next((x for x in idx['dars'] if x['dars'] == no), None)
    if not d:
        sys.exit(f'no dars {no} in index.json')
    parts = [d['text']] + d.get('nukat', []) + d.get('extra', [])
    print(f"dars {no}: {d['title']} — {d['surah']}")
    for p in parts:
        print(f"  {p['book']:10} pages {p['pages'][0]}–{p['pages'][1]}  {p.get('title', '')}{'  (incomplete source)' if p.get('partial') else ''}")
    if folder:
        import fitz
        out = os.path.join(folder, '01_sources')
        os.makedirs(out, exist_ok=True)
        for p in parts:
            src = os.path.join(HERE, 'pdf', books[p['book']]['file'])
            if not os.path.exists(src):
                sys.exit(f"missing {src}: run python sources/fetch_sources.py {p['book']}")
            a, b = p['pages']
            doc = fitz.open()
            doc.insert_pdf(fitz.open(src), from_page=a - 1, to_page=b - 1)
            name = os.path.join(out, f"{p['book']}_p{a:03d}-{b:03d}.pdf")
            doc.save(name)
            print('  wrote', name)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(int(sys.argv[1]), *sys.argv[2:3])
