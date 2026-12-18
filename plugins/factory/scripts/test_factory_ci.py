#!/usr/bin/env python3
"""Checks the auto-merge decision against the cases that must never merge. Run by validate.yml."""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from factory_ci import automerge_decision  # noqa: E402

SHA = "abc"
REQUIRED = ["gates", "evals", "factory / review", "factory/merge-gate"]


def pr(**over):
    base = {"state": "open", "draft": False, "head": {"sha": SHA},
            "base": {"ref": "main", "repo": {"default_branch": "main"}},
            "labels": [{"name": "risk:low"}], "mergeable_state": "clean"}
    base.update(over)
    return base


def runs(**conclusions):
    names = {"gates": "gates", "evals": "evals", "review": "factory / review"}
    out = []
    for i, (key, name) in enumerate(names.items()):
        c = conclusions.get(key, "success")
        out.append({"id": i, "name": name, "status": "in_progress" if c is None else "completed", "conclusion": c})
    return out


GATE_OK = [{"context": "factory/merge-gate", "state": "success"}]


def decide(p=None, r=None, s=None, risk="low"):
    return automerge_decision(p or pr(), r or runs(), GATE_OK if s is None else s, risk, REQUIRED, SHA)[0]


cases = [
    ("green low-risk PR merges", decide(), True),
    ("a skipped check counts as passing", decide(r=runs(evals="skipped")), True),
    ("medium risk merges only when the ceiling allows it",
     (decide(pr(labels=[{"name": "risk:medium"}])), decide(pr(labels=[{"name": "risk:medium"}]), risk="medium")), (False, True)),
    ("high risk never merges", decide(pr(labels=[{"name": "risk:high"}]), risk="medium"), False),
    ("no risk label", decide(pr(labels=[])), False),
    ("needs-human label holds it", decide(pr(labels=[{"name": "risk:low"}, {"name": "factory:needs-human"}])), False),
    ("do-not-merge label holds it", decide(pr(labels=[{"name": "risk:low"}, {"name": "do-not-merge"}])), False),
    ("failing review", decide(r=runs(review="failure")), False),
    ("pending eval", decide(r=runs(evals=None)), False),
    ("merge gate pending", decide(s=[{"context": "factory/merge-gate", "state": "pending"}]), False),
    ("merge gate missing", decide(s=[]), False),
    ("merge gate failing, as when a human approval is owed", decide(s=[{"context": "factory/merge-gate", "state": "failure"}]), False),
    ("the latest run of a check decides, so a later failure overrides an earlier pass",
     decide(r=runs(gates="success") + [{"id": 9, "name": "gates", "status": "completed", "conclusion": "failure"}]), False),
    ("a newer commit exists", decide(pr(head={"sha": "def"})), False),
    ("stacked PR", decide(pr(base={"ref": "feature", "repo": {"default_branch": "main"}})), False),
    ("draft", decide(pr(draft=True)), False),
    ("merge conflict", decide(pr(mergeable_state="dirty")), False),
]

failed = [name for name, got, want in cases if got != want]
for name in failed:
    print("FAILED:", name)
if failed:
    sys.exit(1)
print(f"{len(cases)} auto-merge cases ok")
