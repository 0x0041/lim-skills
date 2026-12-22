# Numbers from your own calculations, from two calculations and from proxies

Load when the report rests on a calculation: a score computed by a script, two results for one value (yours and a child's), or a quantity derived from public counters.

## The outcome is computed the way the scoring side computes it

- When a platform, a benchmark or a contract defines the result, use its definition, not the most convenient one. A convenient shortcut (the last value instead of the average the rules prescribe, a substring match instead of the official scorer) can create an effect that does not exist.
- In the brief give the definition of the outcome verbatim from the rules and require both versions, the convenient one and the official one, before any conclusion about a small effect. The difference between them is a separate table row.
- Re-running someone else's script proves reproducibility, not the correctness of the method: for the main calculation write your own short implementation of the key statement.

## A value from two calculations is not a range

- Give both series separately and in one base.
- Typical mix-ups that only an independent recomputation from raw data removes: absolute units against percent; per item against per request; "out of 10" against "out of 11"; the standard error against half of the confidence interval; before and after deductions.
- Before assembly write down the base and the denominator of every value. In the listings of your checks print the base in the label itself: a mixed-up label travels into the report, the journal and the verification map and outlives the first correction.
- Require the same line from the child: base, denominator, what is included.

## Proxies and cohorts from public counters

When demand or usage is derived from public numbers (downloads, runs, users, stars):

- First find out what the platform generates itself, such as automatic daily tests and mirrors, and subtract it. Otherwise it is counted as real use.
- Rest the main argument on something observed directly (users, reviews), not on a derived proxy. Compare the proxy with one or two projects that published the real figure and say how many times it is off. With an error of several times "nobody reached N" proves almost nothing.
- Show zeros and small shares by the age of the cohort: if many entries are less than a month old, the common denominator lowers the share, and age explains the zero.
- The label of a filter names its real threshold. "Without X" is a false label when the selection lets some X through; compute the strict variant and show it next to the loose one.
- Do not merge observations over different periods into "in half a year". A median of reports that cover from days to a year has no period: name the spread.
- Before turning an accumulated total into a yearly rate, check the accumulation window: a cohort younger than a year taken as a full year understates the result.

## Compute with a command

- Shares, sums, thresholds and differences go through a script, not through the head: individually correct percentages add up to an incorrect sum, and the recommendation depends on the sum.
- Check the final numbers against the files at the moment of sending.
