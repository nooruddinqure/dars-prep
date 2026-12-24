# دروس — Urdu dars material: decks and translations

Tools and lesson files for preparing Islamic dars (درس) in Urdu: PowerPoint decks for
Muntakhab Nisaab lessons, and side-by-side Arabic/Urdu translation PDFs.
The working rules (fonts, layout, intake questions, checks) are in [AGENTS.md](AGENTS.md).

## What is here

| Folder | Contents |
|---|---|
| `sources/` | The source books as **links only** (`sources.json`), an index of every Muntakhab Nisaab dars with its surah and page numbers (`index.json`), and scripts to download the books and cut out one dars |
| `_shared/pptx_kit/` | Deck generator (right-to-left Urdu, Arabic ayat, phrase tables, speaker notes) and its checks |
| `_shared/theme/` | Colour theme and backgrounds every deck uses |
| `muntakhab_nisaab/` | One folder per lesson: notes, build scripts and speaker notes |
| `tarajim/` | Translations, e.g. al-Aqidah al-Tahawiyyah (Arabic right, Urdu left, phrase by phrase) |

The books themselves, transcriptions of them and built decks/PDFs are **not** in this
repository: they belong to their publishers. Finished decks and PDFs are attached to
[Releases](../../releases).

## Muntakhab Nisaab: two sources for every dars

1. **The text**: «مطالعۂ قرآنِ حکیم کا منتخب نصاب» (`MN-text-1`, `MN-text-2`)
2. **Tadreesi Nukat**: «نکات برائے درس و تدریس» (`TN-1` … `TN-6`)

Both are published free by Tanzeem-e-Islami and Quran Academy (Anjuman Khuddam-ul-Quran Sindh).

```
python sources/fetch_sources.py                 # download all books from the publishers
python sources/get_dars.py 8                    # show dars 8: Surah at-Taghabun and its pages
python sources/get_dars.py 8 muntakhab_nisaab/p2_04_surah_taghabun   # copy those pages into the lesson
```

`index.json` maps all 31 dars. Tadreesi Nukat part 6 (Surah al-Hadid) uses Quran Academy's
2022 new edition; the older file on the same sites has only its first 24 pages. Parts 1–5 are
listed in both editions (old files and Quran Academy's new editions), with pages for each.

## Requirements

- Python 3 with `pymupdf` (`pip install pymupdf`)
- Windows with PowerPoint, for the deck overflow check (`check.ps1`)
- Google Chrome, for the translation PDFs
- Fonts (not included, install them yourself): **Jameel Noori Nastaleeq** (Urdu) and
  **Al Mushaf** (Arabic)

## Corrections

The Urdu translations and notes in this repository were prepared with AI assistance and
should be checked by a scholar before use. Corrections are welcome as issues or pull requests.
