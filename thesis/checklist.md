# Thesis checklist

Status: draft

How it works:

* While the status is `draft`, GitHub checks the writing rules on every push.
* For hand in, change the status to `ready`. Then GitHub also checks that every part exists,
  that the research question is word for word the same, and that every box below is ticked.

The chapters go into thesis/text/, one file for each part, as .tex or .md:
abstract, introduction, background, related_work, method, results, discussion, conclusion, ai_use, declaration.

## Asked by BTU

- [ ] The thesis is in English
- [ ] Every use of generative AI is named and documented
- [ ] Every source is cited, for words and for ideas
- [ ] The declaration of authorship is signed, and every sentence in it is true
- [ ] The thesis text was not published before hand in
- [ ] Three printed and bound copies and a digital copy are ready
- [ ] The second examiner is named

## Promised in the task sheet

- [ ] Full model against uniform: scores and heatmaps
- [ ] Selected parts shrunk one at a time: heatmap change for each
- [ ] Heatmap change against sensitivity: how well they agree
- [ ] Mixed precision model: which parts stay precise, and why
- [ ] Our way against uniform and sensitivity guided, at comparable budgets
- [ ] WAR, UAR, per class recall, model size and CPU latency
- [ ] Parts chosen with validation or calibration clips only

## Our own rules

- [ ] Abstract states the answer and the main numbers
- [ ] The method is described the same way in every chapter
- [ ] No fact is explained twice
- [ ] Heatmap examples stand beside the numbers
- [ ] Every number comes from a saved result file
- [ ] Limits and negative results are stated
- [ ] I can explain every page in my own words
