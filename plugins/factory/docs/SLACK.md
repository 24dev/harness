# Running the factory from Slack

Claude Tag puts `@Claude` in your Slack channels. Each thread runs a working session in a sandbox, acts under Claude's own identity (it opens PRs as the Claude GitHub App), and posts a live checklist as it works. It's available on Claude Team and Enterprise plans; on Pro and Max, use Claude Code in Slack instead, which runs each session under your own account.

## One-time setup (Claude org admin)

1. Pair Claude Tag with the Slack workspace from the Claude admin settings, and set a monthly spend limit.
2. Add the `harness` plugin to the account Claude Tag runs under, at claude.ai/customize/plugins (marketplace `24dev/harness`). Claude Tag runs in cloud environments, which load only account plugins.
3. Give Claude access to the GitHub repo through the Claude GitHub App (the same app CI uses).
4. Create a channel for the factory (for example `#aria-factory`), add `@Claude`, and connect the repo to that channel. Access is set per channel, so everyone in it works with the same permissions.
5. Test in a private channel first.

## Using it

Start a thread:

> @Claude /harness:start Add a weekly sleep summary card to the app home screen. I'll check back tonight.

- The factory plugin's rules load into the session and route every build request through `/harness:start`.
- If you stay in the thread, it runs attended and grills you there, one question at a time.
- If you say you'll check back, or don't answer, it runs unattended: it writes assumptions into the spec, holds one-way doors as `ready-for-human`, and runs the rest.
- It posts the spec, the ticket graph and finally the hand-back summary in the thread, with links to each PR and which ones wait on your approval.

Other useful prompts:

- `@Claude /harness:start #123` to resume or run an existing spec or ticket.
- `@Claude what's waiting on me?` to list PRs labelled `factory:needs-human` or `factory:stuck`.
- `@Claude review PR 45 against the commandments` for an ad-hoc review.

## Limits

- Claude Tag sessions are sandboxes; long ticket lines may outlive a thread's session. Ticket leads label their PRs `factory:rework-in-ci` before stopping, and the CI rework loop (or PR Steward) carries on.
- It can't approve or merge; the merge gate and branch protection still apply.
