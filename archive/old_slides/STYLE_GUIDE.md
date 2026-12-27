# Presentation Style Guide

Every thesis presentation uses this template.
Do not change the look without a new entry in DECISIONS.md.

## What the supervisor asked for

The initial presentation covers five things.
1. Understanding of the topic.
2. Research background.
3. Problem statement.
4. Main objectives.
5. Tentative work plan with a timeline.

Later presentations follow the same page structure. Only the content changes.

## Look and feel

The deck follows a restrained product keynote style.
1. White page, lots of space, one idea per block.
2. Few words. Large type for the key line, small grey type for notes.
3. Hairline rules and small grey capital labels. No boxes, no fills, no icons.
4. Visuals look physical: rounded blocks with a soft burgundy shade, rounded heat cells.
5. Tables look like a spec sheet: grey label on the left, value on the right.
6. Same fonts, same spacing and the same grid on every page.

## Page structure

Three pages, landscape, 13.333 by 7.5 inches.
Page 1 has the title, a hook and four numbered blocks.
1. Understanding, with the problem.
2. Research question, with a small visual.
3. Evaluation as a spec table.
4. Main objectives and limits.

Page 2 is the work plan. Black bars, a burgundy marker for the thesis end date.
Page 3 is the research background. Four numbered steps show how the thesis uses the
references. Below them a numbered list holds every reference, with the step it serves.

## Content rules

1. Say only what the task description says. Check every line against it.
2. Every claim that comes from a paper carries a citation number in brackets.
3. Citation numbers follow the order in the task description.
4. Page 3 lists every cited paper in number order with author, venue, year and the step it is used in.
5. Spell out every short form in the grey line at the bottom of the page.
6. One idea per line. Short sentences. Simple English.
7. No dashes and no em dashes. Write "per class", "trade off", "8 bit".
8. One visual per block. No icons and no photos.
9. A block holds about 20 words at most.

## Typography

1. Font is Times New Roman everywhere.
2. Page titles are 30 point, or 26 point when the title wraps to two lines.
3. The hook is 18 point italic. The key line of a block is 16 to 18 point.
4. Spec tables and lists are 14 point. Labels are 12 point grey capitals.
5. Glossary, references and footer are 11 to 12 point and grey.

## Colours

The colours live in style.css as variables. The code reads them from there.
1. Near black for text and the plan bars.
2. Greys for labels, rules and notes.
3. Burgundy only on the model and heatmap visuals, the step numbers and the thesis end marker.
4. White page. No blue, no tinted boxes, no shadows.

## Building a deck

1. Put the content in a script under scripts, as in build_initial_presentation.py.
2. Use the shared helpers in src/thesis/slides for visuals and the PDF export.
3. Run: PYTHONPATH=src python3 scripts/build_initial_presentation.py
4. Open the PDF and check the list below.

## Checklist before presenting

1. Three pages, no text cut off, nothing touching the footer.
2. Every line matches the task description.
3. Every cited claim has a bracket number and a reference on page 3.
4. All short forms are spelled out.
5. A text search of the PDF finds no dash characters.
6. The title, hook and research question read in under ten seconds.
