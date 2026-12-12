# CodeRabbit reviews

CodeRabbit is an advisory reviewer. Merge once required CI and the
applicable reviewer gates pass. An absent, skipped, rate-limited, pending,
or unpublished CodeRabbit review does not delay pushing fixes, marking a
PR ready, or merging it.

## Using the bot

Automatic reviews skip drafts because `.coderabbit.yaml` sets
`auto_review.drafts: false`. Marking a PR ready makes it eligible for
automatic review. You can request an optional review on a draft or ready
PR with `@coderabbitai review`, or ask for a full rerun with
`@coderabbitai full review`. Both use the plan's rolling review allowance.
Use `@coderabbitai rate limit` to check the allowance and
`@coderabbitai pause` or `@coderabbitai resume` to control automatic
reviews. Eligible pushes can trigger incremental reviews.

## Triaging feedback

- Verify available findings against the current diff and batch valid fixes
  when practical. Rerun the required CI and reviewer gates for changes
  according to their own rules.
- If you need to attribute a published bot review to a revision, compare
  its `commit_id` from `pulls/<n>/reviews` with the PR head SHA.
- The [Cursor review cycle](../.cursor/rules/pr-bugbot-before-merge.mdc)
  defines Luna and Bugbot requirements for Cursor sessions. Hermes uses
  CI and its luna/standard-development review.
