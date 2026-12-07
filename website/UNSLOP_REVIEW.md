# Unslop review of the study site

Method: unslop by Damir Sokolovsky (@heydamir), https://github.com/heydamir/unslop at commit 620163e, CC BY 4.0. The audit list is its `references/signs.md`; the passes and checklist are its `SKILL.md`. No unslop files are copied into this package.

Reviewed on 2026-12-02 from QA screenshots, three images in all: the desktop home page (1440 wide), the tablet page at 200% text and the phone page at 250% text. Each tall screenshot was cut into side-by-side columns so one image could hold the whole page; the two enlarged-text sheets are kept in `qa/review-sheets/` (from the fourth QA run, before the last fix below; the phone sheet shows the repeated band).

## Direction

- Product: an independent check of whether the paper's response-pattern signals find invalid GSM8K items better than question difficulty alone.
- Character: exact, unhurried, a little dry.
- World: a test publisher's item review: a printed item analysis, a reading budget, a highlighter.
- Moments: the highlighter rails (792 held-out items per ranking, the first 119 swiped yellow, invalid items as ink ticks) and the one interval chart.
- Signature: the highlighter swipe, only on what a reviewer reads: the budget band and the case being read.

## Signs found and fixed

| Where | Sign | Fix |
| --- | --- | --- |
| Desktop, paper and study sections | Big empty band: both halves ran in one narrow left column with the right half of the page bare | The halves sit side by side on wide screens and stack as text grows |
| Desktop and tablet, all paragraphs | Choppy automatic hyphenation ("sig-nals", "an-swers") in short lines | Hyphenation off for paragraphs, list items and evidence values |
| First screen | A status line, "Saved results loaded", sat above the headline as chrome | Visually hidden after load; it still announces to screen readers |
| Tablet 200%, saved item card | Dead space at the bottom of the card, from a height reserved in rem that grew with the text | Reserved height in px, sized to the desktop content |
| Phone 250% | The page was 34,880 px tall; past 16,384 px the screenshot repeated the top of the page, and the reading load was far too long: the headline claim and verdict appeared twice and every detail was open | Duplicates removed, details moved into named disclosures, the bench collapses behind its summary below 60em and opens by default on wide screens; the page is now 15,230 px on the final QA run and its screenshot has no repeated band |
| Review bench, case buttons (QA axe) | Each button's spoken name differed from its visible text | The visible text is the name, with a described-by key line |
| Desktop load (QA Lighthouse) | Layout shift 0.155 as the saved card filled in | Space reserved for the card; shift now 0.033 desktop and 0.037 mobile, under the 0.05 bar |

## Checked and absent

No hue gradients, gradient text, glows, colored shadows or blobs. No emoji or icon set; the legend keys are plain swatches. One accent, highlighter yellow #e6b400, used as a fill under dark ink, with a darker ochre #6e5300 where it has to be a line or text on paper. Headings at weight 400 in Cochin, sentence case throughout, no tracked uppercase labels, no italic, figures in Menlo with tabular numbers. No pills or badges, one primary action on the first screen, no exclamation marks or hype words. Motion is only the user-started step-through; hover changes color in 120 ms, no looping, no `transition-all`, no hover scale. Spacing is on the 4px grid.

Template check: swapping the study name would not make the screen fit another product. The rails, the 119-item swipe and the 13 split GSM8K items exist only for this study.

## Left as is

- The rails are drawn at the true scale of 792 items, so the 15% swipe is a short band at the top of a tall rail. A taller swipe would misstate the budget.
- On phones the review bench is closed until opened. The first-screen action opens it.
- Not checked: a spoken screen-reader session and a usability session with people.
