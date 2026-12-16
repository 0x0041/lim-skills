# Numbers from backtests and from two calculations

Load when the report is built on calculations over market data, on trading rules, on expectations and shares, or on reconciling two calculations (yours and a child's).

## The outcome — computed the way the one who pays computes it

- In a backtest of rules on market prices, compute the outcome the way the one who pays computes it, not the most convenient way. Example: a platform with minute markets resolves by the average of the price (open, high, low, close) over the minute before the window and over the last minute of the window, not by the close at the boundary. On 5-minute windows the share of correct calls for counter-trend rules under this count fell from 53–57% to 48–52% — the "edge" was an artifact of the count.
- In the brief give the definition of the outcome verbatim from the platform's rules and require both versions (the convenient one and the paying one) before any conclusions about a "thin edge"; the difference between the versions — as a separate table row.
- Re-running someone else's script proves reproducibility, not the correctness of the method: for the main calculation write your own short implementation of the key statement.

## A value from two calculations is not a range

- A value from two calculations (your check and the child's calculation) is not a range: give both series separately and in one base.
- Typical mix-ups of bases that only an independent recomputation from raw data removes: cents per share against percent per dollar invested; the outcome by closes against the outcome as the platform computes it; "out of 31" against "out of 32"; the standard error against half of the interval; gross against net after commissions.
- Before assembly write down for every value its base and denominator. In the listings of your checks print the base in the very label and both values side by side ("cents per share" and "% per dollar invested"): a mixed-up label goes into the report, the journal and the verification map and survives the edit by the first refutation.
- In the brief for a calculation require the same line from the child: base, denominator, what is included in the commission.

## Compute with a command

- Shares, sums, thresholds and differences of variants — with a script, not in the head: individually correct percentages add up to an incorrect sum, and the recommendation structure depends on the sum.
- Check the total numbers against the files at the moment of sending.
