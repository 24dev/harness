# Evals

Tests prove code does what we wrote. Evals prove the product does what users need, where the output isn't exact: anything a model generates, and the factory's own agents. This file is the repo's eval policy. It follows Anthropic's [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents), the claude-api skill's `build-eval` and `hillclimb` commands ([Automating eval design and hillclimbing with Claude](https://claude.dev/blog/automating-eval-design-and-hillclimbing/)), and the ClaudeDevs video on evals and hill climbing (15 Dec 2026).

## Which evals a project needs

| The product… | Evals required |
| - | - |
| shows users model-generated output (summaries, insights, coaching, chat) | an eval suite per feature, graded by a strict QC judge, gating every PR that touches it |
| uses models internally (classification, extraction, routing) | an eval suite per model call, programmatic graders wherever the output is constrained |
| has no model in the product | no product evals; record that in an ADR and set `EVAL_OPTIONAL := true`. Behaviour is covered by tests, runtime verification and, where it pays, formal checks |

The factory itself is an agent harness, so it gets evals too: see "Evaluating the factory" below.

## Vocabulary

- **Task** (case): one input with success criteria. **Trial**: one attempt at it; run several, because outputs vary.
- **Grader**: logic that scores a trial. **Transcript**: the full record of a trial. **Outcome**: the end state, which is what we grade, not the path taken.
- **Capability suite**: what the feature should be able to do; starts with a low pass rate so there is a hill to climb.
- **Regression suite**: what it already does; stays near 100% and gates PRs. Capability cases that pass reliably graduate into it.
- **pass@k** (at least one success in k trials) suits internal tools; **pass^k** (all k succeed) suits anything a user sees. User-facing suites report pass^k: at 75% per trial, three in a row is only about 42%.

## The rules

1. **Cases mirror production.** Source them in this order: real production transcripts (de-identified, with retention and consent checked; never raw health data), bug reports and support tickets, five to ten hand-written cases, and only then cases synthesised from the codebase anchored on those. Cases invented from the FAQ don't match what users send.
2. **Test both sides.** Include cases where the behaviour should happen and where it shouldn't (over-triggering is a failure too).
3. **Unambiguous cases.** Two domain experts would reach the same verdict, everything the grader checks is stated in the task, and each case has a reference answer that proves it is solvable. A case that fails on every run is usually broken, not hard.
4. **Cheapest grader that fits.** Programmatic (exact match, label from a set, schema, tests) whenever the output is constrained. Otherwise an LLM judge with a rubric of **checkable claims**, never a 1–5 scale and never "thorough and helpful", which just rewards length. The judge is never the model under test. Give the judge an "unknown" option; one judge per dimension.
5. **Validate the grader before trusting it.** Grade a handful by hand and compare; run the grader twice on the same output and check it agrees with itself; check for timeouts, API errors and cut-off answers so infrastructure noise isn't mistaken for model variance.
6. **Measure noise.** Run the baseline with repeats and record the score with a confidence interval and the run-to-run gap. A change counts only if it beats the noise (in the video, five reruns averaged 70% with a ~4 point gap: anything under 4 points is nothing).
7. **Keep headroom.** If the baseline is ~95% or above, the suite is saturated for quality: add harder cases, or climb cost or latency instead. Scores should rise with stronger models and more thinking; if they don't, suspect the cases or the grader.
8. **Isolate trials.** Clean environment per trial: no shared state, files or git history that leak the answer.
9. **Read transcripts.** Every failure and a sample of passes, every time. Without reading them you can't tell an agent error from a grader error. Don't trust a score until someone has.

## Hillclimbing

Use `/claude-api hillclimb` (it ships with Claude Code; run `claude update` first), or the `eval-engineer` agent, which follows the same guide.

1. **One goal per climb.** Quality, or cost, or latency. For the others, set a floor: the baseline minus the measured noise (in the video: 85 − 4). Cost at quality parity is a strong default once a suite is saturated.
2. **Split train and test** at random, once, and record the split. The climber reads only train transcripts.
3. **Check noise first.** If the noise is bigger than the smallest improvement you'd act on, add repeats or cases before round one.
4. **One root-cause change per round**, on a surface that is cheap to change and whose effect is attributable (system prompt, skill or instruction files, tool descriptions, model, effort). Rewriting the section that causes a failure, or adding a missing rule; not rewording a line.
5. **Keep a change only if train and test both improve beyond noise.** Revert if only train improves (overfitting: in the video, pasting an example reply for a specific complaint lifted train and was undone) or if either regresses or breaks a floor.
6. **When the score stalls for two or three rounds, stop editing** and sort the remaining train failures by cause: ambiguous case, grader bug, harness error, or real failure. Fix the eval before climbing further.
7. **Finish on the best test score** and report it against baseline with confidence intervals. If the gain is within noise, say so and don't merge it.

### Overfitting traps to refuse

- Never paste failure content (a failing case's text or ideal answer) into a prompt.
- Never add tools, paths or phrasings that exist only because the eval has them.
- Keep reference answers out of the model's reach (no public answer keys, no leaked files).
- Watch for a rising score while real behaviour doesn't change: in the video's opening demo, a support assistant went from 62% to 91% while still burying the delivery date in the third paragraph. Read the outputs, not just the number.

## Layout and gate

Suites live in `evals/<suite>/` as described in `evals/README.md`. `make eval` runs every suite's regression split and fails when any rubric dimension drops below its recorded baseline by more than its recorded noise. Baselines change only in a PR that shows the new runs.

## The QC judge

For user-facing generated content, the `qc-judge` agent is a deliberately strict judge at the PR stage (see `.claude/agents/qc-judge.md`). Its hard fails for this product include: diagnosis or treatment advice beyond approved scope, missing escalation for red-flag symptoms, invented facts or numbers, cross-user data leakage, and alarming or shaming language. Calibrate it against a human: when you disagree with a verdict, add the case to the suite with your verdict and fix the rubric.

## Evaluating the factory

The factory is an agent system and drifts like one. Keep a small suite in `evals/factory/` built from real tickets: for each, the ticket, the merged PR as reference, and graders for the outcome (tests pass, review verdict matches a human's, merge danger matches a human's). Re-run it when changing models, agent prompts or skills, and use hillclimb on the agent and skill files with the same rules as above. The `retro` step at the end of each requirement is where new cases come from.
