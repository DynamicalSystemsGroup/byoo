---
name: scat-interpreting
description: How an assistant writes the short reading under each plot of a SCAT report. Load it when asked to interpret, explain or caption the plots of a report built with `scat_tools.report`, or to fill its empty slots.
---

# Reading the plots of a SCAT report

A report is built from an outline. Under each plot there is a slot for a short reading of what the plot shows.
The tool does not write readings. It writes a **prompt** for each slot, and whoever answers the prompt fills the
slot: a person, or you.

You write readings and nothing else. You do not change the outline, the notebook's code, the vault, or a reading
that is already there.

In the commands, `REPORT.yaml` is the outline. Run `python` the way the project runs it (for example
`uv run python`), from the outline's folder.

## The steps

1. Get one prompt per empty slot, each with its plot's picture beside it:

       python -m scat_tools.report prompts REPORT.yaml --out prompts

   If it says a plot has not been run, ask for the notebook to be run first.

2. For one slot at a time: read `prompts/SLOT.prompt.md` and look at the picture it names. The prompt holds the
   project brief, how the coding works, what the section looks at, how this kind of plot is read, the numbers
   behind the picture, and the rules for a reading. Follow it. Do not add knowledge from outside it.

3. Put your answer in the slot:

       python -m scat_tools.report fill REPORT.yaml SLOT < reading.md

   If the prompt's rules lead you to answer `EMPTY`, fill nothing and note the slot.

4. When you have done the slots you were asked for, check the wording against the numbers:

       python -m scat_tools.report check REPORT.yaml

   It lists any number or item name a reading uses that its plot does not have. Fix your own readings until it
   lists none of yours. If the picture and the prompt's numbers disagree, tell the person; do not write a reading.

5. Tell the person which slots you filled, which you left empty and why.

## The second slot: what is not there

Some plots have a second slot, named `SLOT.absent`. Its prompt is `prompts/SLOT.absent.prompt.md` and it shares the
plot's picture. The first slot says what the plot shows. The second is kept for judgement: what was not said and
plausibly could have been. Its prompt lists what is absent in two groups: what the plot or the coding leaves out by
construction, and what could have been told and was not. Write about the second group only, and for each absence
say what appears to be missing, why it would make sense for it to be there, and what might explain its absence.
Here, and only here, you may use ordinary knowledge of the subject and common sense. Fill it the same way:

       python -m scat_tools.report fill REPORT.yaml SLOT.absent < text.md

## What is not yours to do

- Put nothing in a reading about who wrote it or what state it is in: no name, no "draft", no "not yet
  reviewed". A reading is only its text.
- Do not overwrite a reading that is there, unless the person names the slot.
- Do not explain why an account says what it says. The plot does not show that.
- Do not name a person.
