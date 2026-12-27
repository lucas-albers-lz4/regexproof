# Consumer gate pilot measurement protocol

Observe three consenting maintainers installing regexproof and reviewing a
gate for a Python validator they maintain. Ask each person to describe the
guarantee, input source, trust class and domain before starting the timer.
Give participants the same published quickstart. Use these measurements for
the consumer pilot. The corpus admission timings under #550 use a separate
protocol and denominator.

## Observation and scoring

| Measure | Start | Stop and required evidence |
|---|---|---|
| Time to first example | First action to obtain or install regexproof after the instructions are handed over | First successful run of the disposable gate, with `10/10 passed` and a zero exit code |
| Time to a reviewed gate | Same start as the first-example clock | A gate on the participant's validator passes, is installed in the repository's CI, and an independent reviewer confirms the intended guarantee, declared domain and source alignment |
| Completion without coaching | Same start as the first-example clock | The reviewed gate meets the preceding criteria. The participant explains the expected mutation result and what happens when the source changes. The observer answered no setup, contract or troubleshooting questions with implementation instructions |
| Retained repository | UTC timestamp of the first reviewed gate passing in the repository's CI | A successful run of the reviewed gate on a subsequent source revision, more than zero and at most 30 elapsed days after the baseline. A rerun of the baseline revision does not qualify |

Use elapsed minutes for the first two measures, including downloads,
troubleshooting and waiting for review. Record the first confusing step using
one category per attempt (install, scaffold, contract, results, CI, other).
Mark a coached completion as coached even if it meets the time target.
Allow participants to stop at any point. An abandoned attempt stays in the
attempt denominator, and milestones already observed still count. Mark the
remaining milestone as abandoned and leave its elapsed time blank. Mark a
completed milestone with unknown timing as timing missing and exclude it from
timing summaries and from the timed success numerator. List missing values
alongside each timing summary.

The targets are a first example in under 10 minutes and two of the three
attempts reaching an unaided reviewed gate within 30 minutes. The retained
target is three distinct repositories. Use the first qualifying reviewed
gate per repository as the retention baseline. Count a repository once even
if it has multiple participants, multiple gates, or multiple later runs.
A later run must exercise that gate or a reviewed revision of it on a
different source revision.

At the 30-day follow-up, mark each eligible repository as retained, no
qualifying run observed, or follow-up missing. Use the second status only
when the full window was checked and evidence confirms there was no
qualifying run. An attempt with no reviewed CI gate contributes no eligible
repository. Report the distinct eligible repository count beside retention.

## Consent and recording

Explain the study and the optional follow-up before timing the first step.
Ask for consent to record aggregate outcomes and to verify later CI activity.
The participant can stop or withdraw consent. Publish only totals, ranges
where helpful, and counts by obstacle category. Keep no participant names,
repository links, logs, source snippets or quotations in the results. During
the session and follow-up, use an anonymous repository code for deduplication
and record only milestone outcomes, elapsed minutes and eligibility checks.
Discard the worksheet after tallying. There is no automatic telemetry.

## Blank tally

- Consented attempts observed __ / 3
- First example completed __, including __ under 10 minutes
- First example elapsed minutes __, timing missing __, abandoned before example __
- Reviewed gates completed __, including __ unaided within 30 minutes
- Reviewed gate elapsed minutes __, timing missing __, abandoned before review __
- Coached completions __
- First confusing step by category __
- Distinct repositories with a reviewed CI gate __
- Retained repositories __ / 3
- Eligible repositories with no qualifying follow-up run __
- Eligible repositories with follow-up missing __

## Scoring walkthrough

Synthetic attempt A reaches the example at minute 8 and a reviewed gate in
repository R1 at minute 23 without coaching. R1 passes CI again on a different
revision on day 12. Attempt B reaches the example at minute 9 and abandons
during contract review. Attempt C reaches the example at minute 11 and a
reviewed gate in repository R2 at minute 28 without coaching. Follow-up for R2
is unavailable.

The tally is three attempts, two examples under 10 minutes, two unaided
reviewed gates within 30 minutes and one abandonment before review. There are
two eligible repositories, one retained repository and one missing follow-up.
A second record of R1's day-12 run leaves the retained count at one. A separate
successful CI run in R1 on day 18 also leaves it at one.
