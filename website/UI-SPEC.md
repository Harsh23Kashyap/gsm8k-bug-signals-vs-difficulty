# UI spec: review sheet for GSM8K item flags

Written before any markup. The study object is a review queue: 90 LLMs answer GSM8K items, each item gets a score from its response pattern, and a person reads items in score order until a budget runs out. The page is drawn from that queue.

## Audience and job

Readers are researchers in benchmark evaluation and psychometrics, plus the paper's authors. In under a minute they should learn the question, what the paper showed, what we measured on 792 held-out items and that the result is inconclusive. Then they should be able to open one real held-out item, see where each ranking puts it, compare rankings and export a review slip that a bundled checker accepts.

## Direction

- Product: an independent check of whether response-pattern signals find broken GSM8K questions better than question difficulty alone.
- Character: exact, unhurried, a little dry.
- World: a test publisher's item review, with a printed item analysis, a reading budget and a highlighter.
- Moments: the two highlighter rails (all 792 held-out items in each ranking's order, the first 119 swiped yellow, each invalid item an ink tick) and the one interval chart.
- Signature: the highlighter swipe. It marks only what a reviewer reads: the 15% budget band on the rails and the case being read in the list.

## Type pairing

System stacks only, nothing downloaded.

- Headings: Cochin, then Georgia, then serif. Weight 400, size carries the hierarchy.
- Text, labels and controls: PT Sans, then system-ui, then sans-serif. Weights 400 and 600 (600 only for the selected row and the button).
- Figures, item ids and ranks: Menlo, then ui-monospace. Tabular figures everywhere.

Scale (rem, 16px base): 0.875 meta, 1 body, 1.25 lead, 1.5 h3, 2 h2, 2.5 h1 on desktop and 2 on phones. Body line height 1.55, headings 1.2. Measure capped at 68ch.

## Palette with contrast

One warm paper ramp, one accent. Ratios from `palette.json`, checked by `python3 -m prt contrast`.

| Role | Light | Dark |
| --- | --- | --- |
| Page | #faf8f3 | #171614 |
| Raised surface | #f2efe7 | #201f1c |
| Primary text | #1f1d1a | #eeebe3 |
| Secondary text | #4a463f | #c4beb2 |
| Muted text | #625d54 | #9e978a |
| Highlighter fill (accent) | #e6b400 | #e6b400 |
| Accent as ink or line | #6e5300 | #e6b400 |
| Hairline | ink at 10% | paper at 12% |

Text on the highlighter is always primary ink #1f1d1a or the dark page color. Every text pair is at least 4.5 to 1 and every line or control pair at least 3 to 1, in both schemes. No gradients, glows or colored shadows.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Controls 44px tall. Inside a group 8 to 12, between groups 24 to 32, between sections 64. Cards and panels pad 20 or 24.

## Layout archetype

Item review sheet split. First screen: question, the paper's result and our finding on the left, one saved held-out item drawn on its two rails on the right, one action into the bench. Then the paper half beside our half on wide screens, each under a heading that names its setting (development slice of 205 items; held-out 792 items), with the longer details in closed disclosures named by setting. Then the review bench: case list of the 13 split items, rails, compare picker, evidence sheet, step-through and export; it is open by default at 60em and wider and waits behind its summary on narrower screens, so the page stays readable at 250% text on a phone. Then closed disclosures for methods, limits, evidence and sources. As text grows, every row stacks in reading order.

## Signature visualisation

Two vertical rails, one per ranking, each with all 792 held-out items in the order a reviewer would read them, lowest score first. The first 119 positions (15%) carry the highlighter swipe. Each of the 66 items GSM8K-Platinum marks invalid is a short ink tick at its position, so the reader sees how many ticks fall inside the swipe. The selected item gets an accent-ink marker on both rails with its rank. Rails are inline SVG drawn from `data.json`; they carry `role="img"` with a text summary beside them.

The one measured chart: AUROC difference against proportion correct, four rows (Gaussian Rank Mean and the three single signals), each a point with its 95% interval, a zero rule and the 0.07 tie margin. Neutral ink, accent only on the registered primary row.

## Control states

- Case list rows: rest (paper surface, hairline), hover (raised surface), focus (3px ink ring), selected (highlighter fill, `aria-pressed="true"`).
- Compare picker: native select, 44px, ink border at 3 to 1 or more.
- Buttons: primary is ink on paper inverted; secondary is outlined. Disabled is not used.
- Loading: status line with `aria-busy="true"`. Error: plain sentence and a Retry button.

## Motion

Only the step-through moves: user started, 13 steps at 1.6 s each, pausable, stops at the end and on hidden tabs. Under reduced motion the Play button is hidden and Next case steps by hand. Hover changes color only, 120 ms ease-out. No entrance animation, no looping motion.

## Copy tone

Plain sentences, numbers with their denominators, the setting named in every heading. The inconclusive verdict is stated as it is, beside its interval. No exclamation marks, no hype, sentence case.

## References used

1. unslop SKILL.md by Damir Sokolovsky (CC BY 4.0, commit 620163e): one bright element on quiet chrome, so the rails carry the color and everything else stays ink on paper.
2. unslop references/signs.md: the audit list run on the screenshots, recorded in UNSLOP_REVIEW.md.
3. The paper's Figure 1 (left), sensitivity against questions inspected: the rails show the same measure at one budget, the share of invalid items read within the first 15%.
4. WCAG 2.2 success criteria 1.4.3 and 1.4.11: the 4.5 to 1 text and 3 to 1 line thresholds in palette.json, and the rule that highlighter yellow is a fill under dark ink, never a text color on paper.
5. The /ui skill's typography and spacing scale: the 4px spacing grid and the limited weight set.
