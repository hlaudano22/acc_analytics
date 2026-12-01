# Brief: write content.json for one lecture's study pages

Goal: a student (Henry) wants each Accounting Analytics lecture (COMM 5559, Professor Yi Liang, UVA McIntire) turned into
study pages. Each page pairs what was on screen (slide or demo screenshot) with the matching part of the transcript,
lightly cleaned so it reads like a podcast transcript. A build script turns your content.json into HTML and PDF.
You only write content.json. Don't run the build.

SCRATCH = C:\Users\fbw4vt\AppData\Local\Temp\claude\7e4783c1883f887b\b596ec4b-b61c-4e73-b49b-f50fa5b158c9\scratchpad

## Inputs (for lecture D, e.g. 9.15)
- Transcript: the path given in your task. Lines look like `[mm:ss] text` (about one paragraph per minute). Whisper skips
  silence, so there can be time gaps. Auto-generated, so terms are misheard.
- `SCRATCH\work\D\frames_list.txt`: one line per screen change: index, start time, how long it stayed, and whether it
  matched a deck slide (SLIDE dN_s_###, deck number N, slide ###) or is a screenshot (demo: Alteryx, Jupyter, Excel,
  WRDS, Canvas, etc).
- `SCRATCH\work\D\sheet_00.jpg`, `sheet_01.jpg`, ...: contact sheets, 16 frames each, labelled `#index time`. Look at
  ALL of them (Read tool shows images) so you know what each screen shows.
- Example of a finished file: `SCRATCH\work\10.29\content.json`. Match its style, length and tone closely.

## Output: SCRATCH\work\D\content.json (UTF-8)
```
{
 "title": "M.D Topic",                // e.g. "9.15 Regressions and Predictive Analytics". Date without leading zeros.
 "subtitle": "one plain phrase on what was covered",
 "format": "Slides and Alteryx walkthrough",   // what the class was: Slides / Alteryx walkthrough / Python walkthrough / project work, etc
 "header": "COMM 5559 Accounting Analytics, Professor Liang, recorded M/D/2026. Transcript auto-generated (faster-whisper) and lightly cleaned. Student questions are condensed in italics.",
 "sections": [
  {"t": "mm:ss", "h": "Section heading", "blocks": [
     {"img": 3, "p": [["Prof", "paragraph"], ["Note", "condensed student Q&A"]]},
     {"img": 4, "p": [["Prof", "..."]]},
     {"img": null, "p": [["Prof", "text with no new screen"]]}
  ]}
 ]
}
```
- `img` is a frame index from frames_list.txt (or null).

## Rules
1. Order follows the lecture. Each block = ONE screen and the text spoken while it was up. Each screen sits right above its own
   text, so split paragraphs where the screen changes. Never stack two images with no text between them.
2. Skip screens that were only up briefly or that he flipped back to quickly. Skip near-duplicates (same slide/screen
   a second time, small scroll changes) unless the content clearly changed. Keep demo screenshots where the step
   being explained is visible. A typical 75-minute lecture ends up with roughly 20 to 40 blocks.
3. Transcript time and frame time are on the same clock (video time). Use the [mm:ss] stamps to line text up with frames.
4. Light cleanup only. Keep his words and order. Remove filler ("um", "right?", "okay so", repeated starts), fix
   grammar enough to read smoothly, fix misheard terms (CRSP not crisp, Compustat not ComputeStand, WRDS not words,
   CAPM, Fama-French, PERMNO, ROE not AUI, rows not roles, firms not farms, Alteryx tool names, etc). Use the screens to
   check terms. Don't add facts, explanations or summaries of your own.
5. Student help time (one-on-one chatter while students work) gets condensed: a "Note" saying what students worked on
   and roughly how long, then the useful tips he gave, as short "Prof" paragraphs. Garbled student talk becomes a short
   italic Note ("A student asks ... He explains ...") or is dropped.
6. Admin chatter (attendance, logistics) can be shortened to one line. Keep announcements about exams, due dates,
   no-class days.
7. Headings are short and plain. No colons in headings or text where a comma works. No em dashes. Avoid AI-sounding
   words (furthermore, key, crucial, delve). Plain American English.
8. Title topic and format: pick from what was actually taught (look at the slides/screens), e.g. "9.8 Alteryx Basics",
   format "Slides and Alteryx walkthrough".
9. Validate your JSON parses (python: C:\ProgramData\anaconda3\python.exe -c "import json;json.load(open(r'...',encoding='utf8'))").
   Every img index must exist in frames_list.txt.

Report back in 2 or 3 lines: the title, format, number of sections and blocks, and anything odd (missing audio, wrong deck, etc).
