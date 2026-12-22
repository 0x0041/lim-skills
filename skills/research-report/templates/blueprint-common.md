# Common brief for blueprints: second wave of "<topic>"

Copy into `_sources/00-<check>/`, fill in every `<…>`, and give each child the absolute paths of this file and of the first wave's common brief.

First read `<absolute path of the first wave's common brief>`: the context, the boundaries, the source standard, the access terms and the working rules apply here too. One thing is different: instead of a map, this is a plan for one candidate. Do not rewrite or retell the notes of the first wave. Take facts from them with a link to the note, and re-check the key ones against the page saved in its `raw/`.

Excluded from conclusions, do not use: <data of the first wave that turned out to be unusable, by file name; or "none">.

## The blueprint: every section is required

1. **Essence.** Three lines: what is built, for whom, how they will find it.
2. **Product.** The first two or three features in order. For each: the user's task, evidence of the need with a source (where there is none, write "not confirmed"), what people use today, what will be better here, which data or platform it relies on and whether that use is allowed.
3. **The agent's work.** By weeks, up to the first public version and after it; what the tests cover.
4. **The owner's steps.** For each: what to do and how many times. Give time only with a basis, otherwise "not estimated".
5. **Costs.** By item, with a price source; the ceiling before the first real users; what continues to cost after launch.
6. **Outcomes.** Three scenarios after <period>: poor, typical, good, each resting on data with a confidence level. The typical one follows the median of comparable projects, not success stories. Mark your own assumptions as assumptions.
7. **Check before building.** The cheapest one, with a numeric threshold; ready text of the questions to the platform's support (no names or personal data in the text).
8. **Stop criteria.** Numbers and dates relative to the start.
9. **Risks.** Rules, law, technology, dependence on one supplier; what is done about each.
10. **Unknowns** and how to find out.
11. **Verdict.** Build or do not build, and why, in one sentence. A negative verdict is a normal result: do not bend the blueprint towards a yes.

## Output

In your own folder: `blueprint.md` (up to 160 lines), `sources.json` (an array of `{url, title, kind, date, quote}`), saved pages in `raw/`, calculations in `calc/`. The last two lines of `blueprint.md`: "Criterion: met / not met: …" and "Result level: …".

Budget: up to <N> calls. Return up to 15 lines: the verdict, the main feature, the costs before the first users, the typical outcome, what is missing, what was not done, the file paths.
