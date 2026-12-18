#!/usr/bin/env python3
"""Publishes Claude Review verdicts and computes the factory/merge-gate status.

publish: reads the review's structured output, applies the risk-path floor, writes the sticky
         comment, labels and job summary, then sets the merge gate. Exits 1 when the review fails.
gate:    recomputes the merge gate for a PR (run when a human submits or dismisses a review).
triage:  picks the review model (Opus for risky or large PRs, Sonnet otherwise).
automerge: merges a PR once every required check is green, its risk label is within the ceiling and
         nothing holds it for a human. Needs no branch protection.
"""

import base64
import fnmatch
import json
import os
import subprocess
import sys
import time

MARKER = "<!-- factory-review"
GATE_CONTEXT = "factory/merge-gate"
REVIEWER_LOGIN = "github-actions[bot]"
RISK_LABELS = ["risk:low", "risk:medium", "risk:high"]
NEEDS_HUMAN = "factory:needs-human"
STUCK = "factory:stuck"


def gh(*args, input_text=None, check=True):
    result = subprocess.run(["gh", *args], input=input_text, capture_output=True, text=True)
    if check and result.returncode != 0:
        sys.stderr.write(result.stderr)
        raise SystemExit(f"gh {' '.join(args[:3])} failed")
    return result.stdout


def gh_json(*args):
    out = gh(*args)
    return json.loads(out) if out.strip() else None


def env(name, default=None):
    value = os.environ.get(name, default)
    if value is None:
        raise SystemExit(f"missing env {name}")
    return value


def changed_files(repo, pr):
    files = gh_json("api", "--paginate", "--slurp", f"repos/{repo}/pulls/{pr}/files") or []
    return [f["filename"] for page in files for f in page]


def risk_path_hits(files, patterns_path):
    if not os.path.exists(patterns_path):
        return []
    with open(patterns_path) as fh:
        patterns = [line.strip() for line in fh if line.strip() and not line.startswith("#")]
    return sorted({f for f in files for p in patterns if fnmatch.fnmatch(f, p) or fnmatch.fnmatch(f, "*/" + p)})


def find_sticky(repo, pr):
    comments = gh_json("api", "--paginate", "--slurp", f"repos/{repo}/issues/{pr}/comments") or []
    mine = [c for page in comments for c in page
            if c["user"]["login"] == REVIEWER_LOGIN and c["body"].startswith(MARKER)]
    return mine[-1] if mine else None


def parse_sticky(comment):
    if not comment:
        return None
    header = comment["body"].split("-->", 1)[0]
    fields = dict(part.split("=", 1) for part in header.replace(MARKER, "").split() if "=" in part)
    data = json.loads(base64.b64decode(fields["data"]).decode()) if "data" in fields else {}
    return {"sha": fields.get("sha"), "round": int(fields.get("round", "0")), "review": data}


def ensure_labels(repo):
    colours = {"risk:low": "0e8a16", "risk:medium": "fbca04", "risk:high": "b60205",
               NEEDS_HUMAN: "d93f0b", STUCK: "5319e7"}
    for name, colour in colours.items():
        gh("api", f"repos/{repo}/labels", "-f", f"name={name}", "-f", f"color={colour}", check=False)


def set_labels(repo, pr, add, remove):
    for label in remove:
        gh("api", "-X", "DELETE", f"repos/{repo}/issues/{pr}/labels/{label}", check=False)
    if add:
        gh("api", f"repos/{repo}/issues/{pr}/labels", *sum((["-f", f"labels[]={a}"] for a in add), []))


def set_status(repo, sha, state, description, url):
    gh("api", f"repos/{repo}/statuses/{sha}", "-f", f"state={state}", "-f", f"context={GATE_CONTEXT}",
       "-f", f"description={description[:140]}", "-f", f"target_url={url}")


def human_approved_head(repo, pr, head_sha):
    reviews = gh_json("api", "--paginate", "--slurp", f"repos/{repo}/pulls/{pr}/reviews") or []
    latest = {}
    for review in (r for page in reviews for r in page):
        if review["user"]["type"] == "Bot" or review["state"] not in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            continue
        latest[review["user"]["login"]] = review
    for login, review in latest.items():
        if review["state"] != "APPROVED" or review["commit_id"] != head_sha:
            continue
        perm = gh_json("api", f"repos/{repo}/collaborators/{login}/permission") or {}
        if perm.get("permission") in ("admin", "maintain", "write"):
            return login
    return None


def compute_gate(repo, pr, head_sha, url):
    sticky = parse_sticky(find_sticky(repo, pr))
    if not sticky or sticky["sha"] != head_sha:
        return set_status(repo, head_sha, "pending", "Waiting for Claude Review of this commit", url)
    review = sticky["review"]
    if review.get("verdict") != "pass":
        return set_status(repo, head_sha, "failure", "Claude Review failed: fix the findings", url)
    if review.get("needs_human"):
        approver = human_approved_head(repo, pr, head_sha)
        if not approver:
            return set_status(repo, head_sha, "failure", "HUMAN: needs a human approval on this commit (merge danger)", url)
        return set_status(repo, head_sha, "success", f"Risky change approved by {approver}", url)
    return set_status(repo, head_sha, "success", f"Claude Review passed (risk: {review.get('risk')})", url)


def render(review, head_sha, round_no, risk_hits, run_url):
    icon = "✅" if review["verdict"] == "pass" else "❌"
    lines = [
        f"## {icon} Claude Review: {review['verdict'].upper()}",
        "",
        review["summary"],
        "",
        f"**Merge danger:** {review['door']} door · blast radius: {review['blast_radius']} · risk: **{review['risk']}**"
        + (" · ⚠️ **needs human approval**" if review["needs_human"] else ""),
    ]
    reasons = list(review.get("risk_reasons") or []) + [f"risk path: `{p}`" for p in risk_hits]
    if reasons:
        lines += ["", "<details><summary>Why this risk level</summary>", ""] + [f"- {r}" for r in reasons] + ["", "</details>"]
    if review["findings"]:
        lines += ["", "| Severity | Axis | Where | Issue | Fix |", "| - | - | - | - | - |"]
        order = {"blocker": 0, "major": 1, "minor": 2}
        for f in sorted(review["findings"], key=lambda f: order[f["severity"]]):
            where = f"`{f['file']}:{f['line']}`" if f["file"] else "—"
            cells = [f["severity"], f["axis"], where, f["issue"], f["fix"]]
            lines.append("| " + " | ".join(c.replace("|", "\\|").replace("\n", " ") for c in cells) + " |")
    lines += ["", f"<sub>Review round {round_no} · commit `{head_sha[:7]}` · [run]({run_url})</sub>"]
    payload = base64.b64encode(json.dumps(review).encode()).decode()
    return f"{MARKER} sha={head_sha} round={round_no} data={payload} -->\n" + "\n".join(lines)


def publish():
    repo, pr, head_sha = env("REPO"), env("PR"), env("HEAD_SHA")
    run_url = env("RUN_URL")
    max_rounds = int(env("MAX_REVIEW_ROUNDS", "5"))
    raw = os.environ.get("OUTPUT", "").strip()

    try:
        review = json.loads(raw)
        assert review["verdict"] in ("pass", "fail")
    except Exception:
        if os.environ.get("SETUP_MISSING") == "true":
            summary = ("Setup needed: no `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` secret reached the review, so Claude didn't run "
                       "and the change is held. Add one under Settings > Secrets and variables > Actions, then re-run this check.")
            reason = "missing Claude credentials in Actions secrets"
        else:
            summary = "The review run produced no valid verdict, so the change is held. Open the run log, fix the cause, and re-run the Claude Review check."
            reason = "no structured output from the reviewer"
        review = {"verdict": "fail", "risk": "high", "door": "one-way", "blast_radius": "unknown",
                  "needs_human": True, "summary": summary, "findings": [], "risk_reasons": [reason]}

    if any(f["severity"] in ("blocker", "major") for f in review.get("findings", [])):
        review["verdict"] = "fail"

    risk_hits = risk_path_hits(changed_files(repo, pr), env("RISK_PATHS", ".github/factory/risk-paths.txt"))
    if risk_hits:
        review["needs_human"] = True
    if review["risk"] == "high" or review["door"] == "one-way":
        review["needs_human"] = True

    previous = parse_sticky(find_sticky(repo, pr))
    failing_streak = previous and previous["review"].get("verdict") == "fail"
    round_no = previous["round"] + 1 if failing_streak else 1
    stuck = review["verdict"] == "fail" and round_no >= max_rounds

    body = render(review, head_sha, round_no, risk_hits, run_url)
    sticky = find_sticky(repo, pr)
    if sticky:
        gh("api", "-X", "PATCH", f"repos/{repo}/issues/comments/{sticky['id']}", "-F", "body=@-", input_text=body)
    else:
        gh("api", f"repos/{repo}/issues/{pr}/comments", "-F", "body=@-", input_text=body)

    ensure_labels(repo)
    add = [f"risk:{review['risk']}"]
    if review["needs_human"] or stuck:
        add.append(NEEDS_HUMAN)
    if stuck:
        add.append(STUCK)
    remove = [l for l in RISK_LABELS if l not in add] + ([] if NEEDS_HUMAN in add else [NEEDS_HUMAN])
    set_labels(repo, pr, add, remove)

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a") as fh:
            fh.write(body.split("-->", 1)[1] + "\n")

    compute_gate(repo, pr, head_sha, run_url)

    if stuck:
        gh("api", f"repos/{repo}/issues/{pr}/comments", "-f",
           f"body=Claude Review has failed {round_no} rounds in a row. Automated rework stops here; a human needs to look.")
    return 1 if review["verdict"] == "fail" else 0


def triage():
    """Picks the review model: Opus only for risky or large PRs, Sonnet otherwise."""
    repo, pr = env("REPO"), env("PR")
    big = int(env("OPUS_OVER_LINES", "400"))
    info = gh_json("api", f"repos/{repo}/pulls/{pr}")
    files = changed_files(repo, pr)
    hits = risk_path_hits(files, env("RISK_PATHS", ".github/factory/risk-paths.txt"))
    size = info["additions"] + info["deletions"]
    model = env("OPUS_MODEL", "opus") if hits or size > big else env("DEFAULT_MODEL", "sonnet")
    reason = f"risk paths: {', '.join(hits[:5])}" if hits else f"{size} changed lines"
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as fh:
            fh.write(f"model={model}\n")
    print(f"Review model: {model} ({reason})")
    return 0


def gate():
    repo, pr = env("REPO"), env("PR")
    head_sha = gh_json("api", f"repos/{repo}/pulls/{pr}")["head"]["sha"]
    compute_gate(repo, pr, head_sha, env("RUN_URL"))
    return 0


HELD_LABELS = {NEEDS_HUMAN, STUCK, "do-not-merge"}
DEFAULT_REQUIRED = ["gates", "evals", "factory / review", GATE_CONTEXT]
RISK_CEILINGS = {"low": ["risk:low"], "medium": ["risk:low", "risk:medium"]}
MERGEABLE_STATES = {"clean", "unstable", "has_hooks"}


def check_states(check_runs, statuses):
    """Latest result per check name: success, failure or pending."""
    states = {}
    for run in sorted(check_runs, key=lambda r: r["id"]):
        if run["status"] != "completed":
            states[run["name"]] = "pending"
        elif run["conclusion"] in ("success", "neutral", "skipped"):
            states[run["name"]] = "success"
        else:
            states[run["name"]] = "failure"
    for status in statuses:
        states[status["context"]] = {"success": "success", "pending": "pending"}.get(status["state"], "failure")
    return states


def automerge_decision(pr, check_runs, statuses, max_risk, required, head_sha):
    """Returns (merge, reason). Merges only a fresh, mergeable, green PR that no human has to look at."""
    if pr["state"] != "open" or pr.get("draft"):
        return False, "PR is closed or a draft"
    if pr["head"]["sha"] != head_sha:
        return False, "a newer commit exists; its own run decides"
    if pr["base"]["ref"] != pr["base"]["repo"]["default_branch"]:
        return False, f"targets {pr['base']['ref']}, not the default branch (stacked PR)"
    labels = {label["name"] for label in pr["labels"]}
    if labels & HELD_LABELS:
        return False, f"held for a human ({', '.join(sorted(labels & HELD_LABELS))})"
    ceiling = RISK_CEILINGS.get(max_risk)
    if ceiling is None:
        return False, "max_risk must be low or medium"
    if not labels & set(ceiling):
        return False, f"no risk label at or below {max_risk}"
    states = check_states(check_runs, statuses)
    waiting = [name for name in required if states.get(name, "pending") == "pending"]
    if waiting:
        return False, f"waiting for {', '.join(waiting)}"
    failed = [name for name in required if states[name] != "success"]
    if failed:
        return False, f"failing: {', '.join(failed)}"
    if pr.get("mergeable_state") not in MERGEABLE_STATES:
        return False, f"not mergeable ({pr.get('mergeable_state')})"
    return True, "all required checks green, risk within the ceiling, no human hold"


def automerge():
    repo, branch, head_sha = env("REPO"), env("RUN_BRANCH"), env("RUN_HEAD_SHA")
    max_risk = env("MAX_RISK", "low")
    method = env("MERGE_METHOD", "squash")
    required = [c.strip() for c in env("REQUIRED_CHECKS", ",".join(DEFAULT_REQUIRED)).split(",") if c.strip()]
    owner = repo.split("/")[0]

    found = gh_json("api", f"repos/{repo}/pulls?head={owner}:{branch}&state=open") or []
    if not found:
        print("No open PR for this branch.")
        return 0
    number = found[0]["number"]

    pr = gh_json("api", f"repos/{repo}/pulls/{number}")
    for _ in range(5):
        if pr.get("mergeable_state") != "unknown":
            break
        time.sleep(4)
        pr = gh_json("api", f"repos/{repo}/pulls/{number}")
    runs = gh_json("api", "--paginate", "--slurp", f"repos/{repo}/commits/{head_sha}/check-runs?per_page=100") or []
    check_runs = [r for page in runs for r in page.get("check_runs", [])]
    combined = gh_json("api", f"repos/{repo}/commits/{head_sha}/status") or {}

    ok, reason = automerge_decision(pr, check_runs, combined.get("statuses", []), max_risk, required, head_sha)
    print(f"PR #{number}: {'merging' if ok else 'not merging'}: {reason}")
    if not ok:
        return 0

    gh("api", "-X", "PUT", f"repos/{repo}/pulls/{number}/merge", "-f", f"merge_method={method}", "-f", f"sha={head_sha}")
    gh("api", "-X", "DELETE", f"repos/{repo}/git/refs/heads/{branch}", check=False)
    gh("api", f"repos/{repo}/issues/{number}/comments", "-f",
       f"body=Merged automatically: {reason}. Set the repo variable FACTORY_AUTOMERGE to off to stop this.")
    return 0


if __name__ == "__main__":
    commands = {"publish": publish, "gate": gate, "triage": triage, "automerge": automerge}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        raise SystemExit("usage: factory_ci.py publish|gate|triage|automerge")
    raise SystemExit(commands[sys.argv[1]]())
