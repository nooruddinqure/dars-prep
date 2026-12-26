---
name: dars-prep
description: Make an Urdu Islamic dars (درس) as a PowerPoint deck, mudarris (for the teacher to read) or presentation (animated), from Muntakhab Nisaab, Tadreesi Nukat or the user's own notes. Use when the user asks for a dars, a dars deck or slides on a surah, ayat or Islamic topic.
---

# Dars Preparation — تیاریِ درس

The full rules are in `AGENTS.md` at the root of this plugin (two folders above this file).
Read it before starting; it wins wherever this summary is shorter.

## Steps

1. **Ask first** (AskUserQuestion), skipping what the user already said:
   version (mudarris / presentation / both), duration (≈ 1 content slide per minute),
   content source, audience, series and lesson number,
   **opening hadith** (خَيْرُكُمْ مَنْ تَعَلَّمَ الْقُرْآنَ وَعَلَّمَهُ / مَا اجْتَمَعَ قَوْمٌ… / both / none),
   **philosophical points** (only if the user says yes).
2. **Sources**: look the dars up in `sources/index.json`; run `python sources/fetch_sources.py`
   once, then `python sources/get_dars.py <dars no.> <lesson folder>`. Prefer the new
   Tadreesi Nukat edition (`TN-n-new`) and say which edition the slides follow.
3. **Outline**: sections, slides per section, timing. Get a yes before building.
4. **Write** `02_notes/<lesson>.md`, then build with the kit in `_shared/pptx_kit`
   (`lib.Deck(REF)` presentation, `lib.Deck(REF, animate=False)` mudarris).
5. **Check**: `rtl_check.py` must print 0 problems; `check.ps1` must report no overflow;
   look at the rendered PNGs; add notes with `add_notes.py`.

## Content rules

- **Every point on a slide, as a short phrase; all explanation in the speaker notes.**
  An ayah's or hadith's translation is given in full.
- Opening hadith (if chosen) right after the title slide, as an Arabic | Urdu phrase table with reference.
- Dars on a surah: always one slide of **تمہیدی نکات** before the first ayah, merged from the
  Muntakhab Nisaab sources and the introduction in Bayan ul Quran.
- Every ayah or hadith cited is shown with its text and translation before it is explained.
- File names always in English (lowercase, underscores), e.g. `p3_05_surah_hujurat_ruku1_mudarris.pptx`.
- Changes to a finished deck: only the slides asked for, with `amend.py`; never rebuild over it.
- Key words of each ayah are highlighted (`[[word]]`) and explained from a named source (`T_words`);
  a one-line «ربط» before the next ayah where relevant.
- Every shaan-e-nuzool is carried to today: the report → the general principle → a concrete
  present-day situation. Where an ayah teaches a conduct, add examples of the companions' practice.
- Philosophical points (if chosen): the philosophy related to the concept, placed **with the
  ayah and/or topic** it belongs to, not in a separate section; sources named in the notes.
  Propose them to the user first; only the points the user approves go into the deck.
- Urdu in Jameel Noori Nastaleeq, Arabic in Al_Mushaf, no Latin characters, Urdu digits.
- Ayah with translation → phrase table (`T_ayah_table`), compact, one meaningful phrase per row.
- Fill the slide: card grid, word study, two columns, flow or table, never a half-empty list.
- Never commit books, book transcriptions, fonts or built decks to git.
