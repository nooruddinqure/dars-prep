"""Download the source books listed in sources.json from their publishers into sources/pdf/.

usage:  python sources/fetch_sources.py            download every missing book
        python sources/fetch_sources.py TN-2 TN-3  download only these ids

A book that is already there is skipped. When sources.json gives a sha256, the file is checked
against it; a mismatch is reported (the publisher may have replaced the file).
"""
import hashlib, json, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'pdf')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def fetch(book):
    dest = os.path.join(OUT, book['file'])
    if not os.path.exists(dest):
        print(f"downloading {book['id']} ...", flush=True)
        req = urllib.request.Request(book['url'], headers={'User-Agent': 'dars-fetch/1.0'})
        tmp = dest + '.part'
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp, 'wb') as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        os.replace(tmp, dest)
    digest = sha256(dest)
    want = book.get('sha256')
    state = 'ok' if not want or want == digest else 'CHANGED (sha256 differs from sources.json)'
    print(f"{book['id']:10} {os.path.getsize(dest) / 1e6:7.1f} MB  {state}")
    return digest


def main(ids):
    sys.stdout.reconfigure(encoding='utf-8')
    os.makedirs(OUT, exist_ok=True)
    books = json.load(open(os.path.join(HERE, 'sources.json'), encoding='utf-8'))['books']
    for b in books:
        if not ids or b['id'] in ids:
            try:
                fetch(b)
            except Exception as e:
                print(f"{b['id']:10} FAILED: {e}")


if __name__ == '__main__':
    main(sys.argv[1:])
