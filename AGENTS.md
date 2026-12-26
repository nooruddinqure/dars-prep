# Dars workspace: rules for making Islamic dars decks

This folder produces Islamic dars (درس) material, mainly **PowerPoint decks in Urdu**
(right-to-left), with Arabic ayat. Every new dars follows the intake, layout and build rules below.

## 0. Fixed rule: fonts

- **All Urdu text: Nastaleeq** (Jameel Noori Nastaleeq).
- **All Arabic text (ayat, ahadith, duas, Arabic words): Al_Mushaf.**
- This applies in every deck, version, table, title, footer and speaker note; no other font
  may appear in Urdu or Arabic text. Check it in the built deck before handing it over.
- **No Latin characters anywhere in the text** (slides and notes): no English letters, no English
  digits, no English punctuation; they break right-to-left lines. Use Urdu digits (۰–۹) and
  Urdu/Arabic punctuation: ، ؛ ؟ ۔ ٪ and ’’ ‘‘ for quotes. `lib.py` converts digits and these
  punctuation marks automatically and marks the remaining neutral characters (: — ( ) etc.) right-to-left;
  English words (e.g. "Space", "Time") must be written in Urdu or left out.
  `rtl_check.py` must report **0 problems** before a deck is handed over.

## 1. Intake: ask before making anything

Before writing content or building a deck for a new dars, ask the user these questions
(use AskUserQuestion; skip only what the user has already answered in the request):

1. **Version**: which deck(s)?
   - **Presentation (پریزنٹیشن)**: visual and **animated** (click animations, transitions),
     designed for showing on a screen to the audience.
   - **Mudarris (مدرس)**: **for the teacher to read from**. Large fonts, simple layout,
     **no animations**, one idea per slide, full text written out so it can be read aloud.
   - **Both**: two decks built from the same content file.
2. **Duration** in minutes. Default pace: **about 1 content slide per minute**
   (40 min ≈ 40 content slides, plus title, divider and closing slides).
   Propose the slide count and outline before building.
3. **Content**: what the dars is built from, and its topic or central ayat. Usual sources:
   - Muntakhab Nisaab course text + Tadreesi Nukat (merge both; where they differ keep both views,
     where one gives more detail build on the fuller one)
   - The user's own notes or a topic (draft it, the user checks it)
   - Video or bayan transcripts
   - Other books or PDFs the user provides
4. **Audience and program type** if not obvious (رفقاء / عام سامعین / workshop / ...).
5. **Series and lesson number**, to name the folder (see section 2).
6. **Opening hadith**: open the dars with the virtue of studying the Quran? (one, both, or none)
   - «خَيْرُكُمْ مَنْ تَعَلَّمَ الْقُرْآنَ وَعَلَّمَهُ» (صحیح بخاری ۵۰۲۷)
   - «مَا اجْتَمَعَ قَوْمٌ فِي بَيْتٍ مِنْ بُيُوتِ اللهِ يَتْلُونَ كِتَابَ اللهِ وَيَتَدَارَسُونَهُ بَيْنَهُمْ إِلَّا نَزَلَتْ عَلَيْهِمُ السَّكِينَةُ وَغَشِيَتْهُمُ الرَّحْمَةُ وَحَفَّتْهُمُ الْمَلَائِكَةُ وَذَكَرَهُمُ اللهُ فِيمَنْ عِنْدَهُ» (صحیح مسلم ۲۶۹۹)
   If yes, it goes right after the title slide as a phrase table (`T_ayah_table`) with its reference.
7. **Philosophical points**: add them? Only when the user says yes, never by default.
   They are the philosophy related to the concept being taught (the reasoning, wisdom and
   arguments behind it), and they sit **with the ayah and/or topic they belong to**, not in a
   separate section. Mark them on the slide so they read as an addition, and name any thinker
   or book they come from in the notes.
   **Every philosophical point is approved by the user before it goes into a deck**: first list the
   proposed points (with the ayah each belongs to and its source) for the user to accept or reject,
   then add only the accepted ones.

Show the outline (sections, slide count per section, timing) and get a yes before building.

## 2. Folder layout

```
dars/
├─ AGENTS.md                 these rules
├─ sources/                  list of source books (links only), surah → page index, fetch scripts
│  ├─ sources.json           each book: official link, file name, sha256
│  ├─ index.json             Muntakhab Nisaab: dars → surah, text pages, Tadreesi Nukat pages
│  ├─ fetch_sources.py       downloads the books into sources/pdf/ (not in git)
│  └─ get_dars.py            copies one dars's pages into a lesson's 01_sources
├─ _shared/
│  ├─ pptx_kit/              lib.py, comp.py, viz.py, pictures.py, amend.py, add_notes.py, rtl_check.py, legible_check.py, check.ps1
│  ├─ theme/reference_theme.pptx   backgrounds, colours and fonts every deck copies
│  ├─ lesson_template/       empty lesson folder to copy
│  └─ example/               a 4-slide example lesson script

Lessons live OUTSIDE this folder, on the user's Google Drive (never in git):
G:\My Drive\dars\
└─ <series>/                 e.g. muntakhab_nisaab, khutbaat, ramadan
   ├─ LESSONS.md             list of lessons made so far
   └─ <lesson folder>/
      ├─ 01_sources/         original PDFs and their Markdown conversions, never edited (not in git)
      ├─ 02_notes/           the merged lesson plan (.md): the single content source for both decks
      ├─ 03_build/           scripts that generate the deck(s), speaker notes JSON, fit.json
      ├─ 04_output/          final decks only
      └─ _archive/           older drafts and superseded decks (never delete, move here)
```

- **Muntakhab Nisaab sources**: two sets are used for every dars: the main text
  (مطالعۂ قرآن حکیم کا منتخب نصاب, `MN-text-1/2`) and Tadreesi Nukat (`TN-1`..`TN-6`).
  Look the dars up in `sources/index.json`, run `python sources/fetch_sources.py` once, then
  `python sources/get_dars.py <dars no.> <lesson folder>` to put its pages into `01_sources`.
  TN-6 (Surah al-Hadid) is the 2022 new edition; the old `BU-9-33` file is incomplete (24 pages).
  TN parts 1–5 exist in two editions: the old files (`TN-1`..`TN-5`, used by the lessons so far)
  and Quran Academy's new editions (`TN-1-new`..`TN-5-new`, 2021–22, fuller). `index.json` gives
  both; prefer the new edition for new lessons and mention which one the slides follow.
- **Bayan ul Quran** (Dr Israr Ahmad), all 114 surahs as Markdown, is on the user's Drive:
  `G:\My Drive\dars\_sources\bayan_ul_quran\NNN_<surah>.md` («تمہیدی کلمات», then each ayah with
  translation and tafseer). Read it from there. Private copy: never in git.
- **Web findings**: everything looked up online (hadith text and grading, quotations, references) is
  saved as records in `G:\My Drive\dars\_sources\web_findings\findings.jsonl` (fields in its README) and
  passed to the knowledge graph session. Look there before searching the web again.
- **Read a scanned page only once**: whatever is read from a scanned book is saved the same day as
  Markdown in the lesson's `01_sources` (`<book>_p<from>-<to>.md`). Look there before opening a PDF.
- **Git**: the folder is a public GitHub repository. Never commit books, transcriptions of books,
  other people's translations or tafseer, fonts, or built decks/PDFs (`.gitignore` covers them).
  Only links, our own scripts, notes, outlines and translations go in. Share finished files
  through GitHub Releases.
- **Lesson folder names**: Muntakhab Nisaab uses the Tadreesi Nukat numbering,
  `p<part>_<NN>_<topic>` (e.g. `p1_05_hamim_sajdah_30_36`, `p2_01_haqeeqat_e_imaan_surah_fatiha`).
  TN-1 counts «حقیقت و اقسامِ شرک» as its 4th dars, so Ha Mim Sajdah is `p1_05` although
  `index.json` lists it as dars 4 of the text.
  Other series use `<NN>_<topic>`. Latin letters, lowercase, underscores.
  Confirm the number with the user when unsure.
- **File names are always in English** (Latin letters, lowercase, underscores), for decks, scripts,
  notes and folders; Urdu titles belong inside the deck. Final decks:
  `<lesson folder>[_<part>]_mudarris.pptx` and `..._presentation.pptx`,
  e.g. `p3_05_surah_hujurat_ruku1_mudarris.pptx`.
- Only final decks go in `04_output`. When a deck is replaced, move the old one to `_archive`.
- Before moving, renaming or archiving existing decks, ask the user **file by file**.
- PowerPoint lock files (`~$*.pptx`) are leftovers: delete them only when that deck is not open.

## 3. Design rules

Shared by both versions:
- Fonts: **Jameel Noori Nastaleeq** for Urdu, **Al_Mushaf** for Arabic, never a Latin font
  in Urdu/Arabic text (`lib.py` splits runs by font coverage and handles RTL marks).
- **Tamheedi nukaat**: when the dars is mainly on a surah, there is **always exactly one slide**
  «سورۃ … — تمہیدی نکات», after the opening hadith and before the first ayah: theme, period of
  revelation, link with the neighbouring surahs, main subjects. Take the points from **both** the
  Muntakhab Nisaab sources (text + Tadreesi Nukat) and the «تمہیدی کلمات» of Bayan ul Quran;
  explanation and which book each point is from go in the notes. The surah's division into parts
  follows the source, never one of our own.
- **Text before explanation**: every ayah or hadith a slide discusses or cites is first shown with its
  Arabic text, full translation and reference; never only a reference.
- **Shaan-e-nuzool always reaches today**: when an ayah has a specific occasion of revelation, first
  show the report (text, translation, reference), then one slide «شانِ نزول سے آج تک»: what happened
  then → the general principle (the wording is general even when the cause is specific) → a concrete
  situation of our own time where it applies. The present-day example must follow from the ayah.
- **No companion is named with a mistake** (decks are shown in public): where a report mentions a companion's
  slip, write «[ایک صحابی]» in square brackets in place of the name, in the Arabic, the translation and the notes;
  the reference stays.
- **No forced links**: do not bring in terms or a scheme that the ayah and its sources do not mention, only to make
  a relationship.
- **A word is explained only after it has appeared**: the slide on a word comes after the ayah that contains it.
- **Examples from the companions**: where an ayah teaches a conduct (such as adab), show how the
  companions practised it, from authentic reports. When one report carries more than one lesson,
  give each lesson its own point.
- **Key words of every ayah**: mark the important words and concepts in the ayah table, in the Arabic and its
  translation, with `[[word]]` (e.g. عدل and قسط). When they need explaining, a «اہم الفاظ» slide follows the
  ayah (`T_words`: word, meaning, what to notice); a central concept also gets its related ayat or hadith with
  text and translation. Meanings come from a source (e.g. al-Mufradat of Raghib), named in the notes.
- **Link to the previous ayah**: where there is a relevant link, one short line «ربط: …» stands above the next
  ayah (`T_ayah_table(..., link='…')`). One line only; the source of the link goes in the notes.
- Theme: green / gold / cream, from `_shared/theme/reference_theme.pptx`
  (colours and backgrounds are defined in `lib.py`).
- Urdu digits (۱۲۳) and Urdu list numbering (۱۔ ۲۔), not Latin.
- Arabic ayat: always with surah and ayah reference; check the text against the source.
- **Speaker notes on every slide in both versions**: points to explain, references, and a time cue.
- **Slide text = short points, never long sentences** (both versions). Turn each sentence into a
  few words or a short phrase, e.g. «مدنی سورۃ»، «خطاب: براہِ راست مسلمانوں سے»، «اہم قرآنی مضامین کا خلاصہ».
  Exception: an ayah's or hadith's translation is given in full.
- **Every point is on a slide; the explanation is in the notes.** Each point of the content
  appears on some slide as a short phrase, so the slides alone cover the whole dars. All the
  explaining (details, examples, references, stories) goes into the speaker notes, so nothing
  from the source is lost.
- **Fill the slide, no large empty areas.** Short points must not sit in a full-width list that
  leaves half the slide blank. Pick the layout from the content:
  - 2–6 short points → card grid (`T_grid`, e.g. 2×2), the key point highlighted (`hl=True`)
  - a word or term with its meanings → `T_word_study` (big word card on the right,
    key | value cards on the left, key and value on one line)
  - comparison → `T_two_col`; sequence → `T_flow`; structured data → `T_table`
  Look at the rendered slide and fix empty space before handing it over.
- **Ayah or hadith with translation → phrase table** (`T_ayah_table`): Arabic on the right,
  its Urdu translation on the left, **split into meaningful phrases** (one phrase per row, as
  Tadreesi Nukat splits them). The table is **compact**: tight line spacing and small cell padding,
  so as many phrases as possible fit on one slide (a 6-phrase ayah fits on one slide at
  Arabic 36 / Urdu 34 pt). Only when they truly don't fit, the ayah continues on the next slide,
  titled «… (جاری)».

**Presentation version**: visual and animated
- Fade/rise click animations and push transitions (as in `lib.py`).
- Tables, diagrams and cards to show structure; short text on each slide.
- **Picture first**: where a picture helps (an incident, a parable, a present-day example), a full-screen picture opens
  the slide and the first click reveals the content (`Slide.cover`). The user makes the pictures: the build writes a
  file of image prompts with file names into `02_notes`; the pictures go into `03_build/images` and
  `pictures.py deck.pptx <folder>` puts them in. No faces and no text in the pictures.
- **Sizes**: Arabic and translation of an ayah or hadith at least **40 pt**; nothing on screen under **32 pt**
  (so no footer, tracker or slide number).
- **Whole screen**: thin border, small margins (`lib.Deck(REF, bg={'content': wide_bg.png})`).
- **Strong contrast**: very dark on very light or the reverse, also in coloured boxes.
- Diagram parts are in `viz.py`: `T_reveal` (whole Arabic first, then one click per phrase's translation),
  `T_then_now`, `chain`, `scale`, `node`/`arrow`/`join`, `picture` (labelled slot inside a slide),
  small drawings `man`, `woman`, `house`, `mosque`, `crate`, and the map `pakistan`.

**Mudarris version**: for reading
- Same theme, **no animations or transitions**.
- Large text: Urdu about **32–40 pt**, Arabic ayat larger; one idea per slide.
- Plain layout, no decorative clutter.

## 4. Build and check

1. Write or merge the content into `02_notes/<lesson>.md` first; both decks come from it.
2. In `03_build/`, write a content script that imports the kit from `_shared/pptx_kit`
   (see `_shared/example/example_dars.py`) and builds the deck(s):
   `lib.Deck(REF)` for the presentation, `lib.Deck(REF, animate=False)` for the mudarris version.
   Text markup: `{arabic}` switches to Al_Mushaf, `**bold**`.
3. Run `rtl_check.py deck.pptx` (must print 0 problems), for a presentation also `legible_check.py deck.pptx`
   (sizes and contrast, 0 problems), then run `check.ps1` (it opens the deck in PowerPoint and reports overflowing text boxes and tables)
   and fix every overflow before handing the deck over.
4. Add speaker notes with `add_notes.py deck.pptx notes.json`. JSON format:
   `{"<slide no.>": ["point 1", "point 2", ...]}`; each value must be a **list** of points
   (a plain string breaks into one paragraph per character). Mark Arabic in notes with `{...}`.
5. Look at rendered slides (export PNGs with `check.ps1 -outdir`) before saying a deck is done.

**Amendments**: when the user asks for a change in a finished deck, change **only those slides**, never
rebuild the deck over it (the user may have edited it in PowerPoint). Edit the slide in the lesson script,
then run `amend.py deck.pptx new_build.pptx --slides 8,22 [--add 12] [--drop 30]` from the kit
(newer lesson scripts wrap it: `python <script>.py --amend 8,22`). First read those slides in the deck
itself, so that a hand edit on them is carried into the script and not lost. The deck must be closed in
PowerPoint; the previous version is kept in `_archive`. Then check the changed slides as above.
Keep each slide's speaker notes right under the slide in the script, so that a change stays local.

## 5. Lessons so far

The user's own lessons (notes, build scripts, decks) are **not in git**: they are on Google Drive
in `G:\My Drive\dars\<series>\`. The list of lessons made so far is
`G:\My Drive\dars\muntakhab_nisaab\LESSONS.md`; update it whenever a lesson is added or a deck
version is made. Lesson scripts find the kit through the `DARS_HOME` environment variable
(default: this folder), e.g.
`DARS = os.environ.get('DARS_HOME', r'<path of this folder>')`.
