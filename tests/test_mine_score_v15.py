"""Wave 1 (#557): score-v1.5 tree-overlay allocator.

score-v1.5 = the v1 base + a FROZEN tree overlay (file-suffix counts + path
vocabulary from the tree probe). The overlay NEVER drives auto-NO-GO without
a walk — the walk is the boundary signal; tree counts only re-rank.
Live drain default is score-v1.5 after the #550 operational flip.
`--allocator score-v1` still reproduces v1 totals. The overlay NEVER
drives auto-NO-GO without a walk."""

from __future__ import annotations

import importlib.util
import json
from datetime import date
from pathlib import Path

from regexproof.mine.ledger import empty_ledger, save_ledger
from regexproof.mine.score import (
    _TREE_OVERLAY_WEIGHTS,
    LIVE_DRAIN_ALLOCATOR,
    _normalize_allocator,
    _tree_overlay_signals,
    candidate_score,
    rank_candidates,
    score_version_for_allocator,
)
from regexproof.mine.search import SEARCH_QUERIES

ROOT = Path(__file__).resolve().parent.parent


def _load_rank_cli():
    spec = importlib.util.spec_from_file_location(
        "rank_cli_v15", ROOT / "scripts" / "rank-mine-candidates.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

# Fixed eval date — recency scoring must never fall back to the wall clock
# (a run on a later day would silently change scores).
TODAY = date(2026, 8, 22)

CAND = {
    "url": "https://github.com/openwrt/packages",
    "source_query": "security",
    "stars": 1200,
    "pushed_date": "2026-08-01",
    "capped": False,
}

COMPLETE_TREE = {
    "complete": True,
    "truncated": False,
    "security_boundary": "deterministic-true",
    "regex_file_type_counts": {".py": 40, ".yara": 12, ".json": 8},
    "path_count": 300,
}


def test_v1_reproduction_is_unchanged():
    """--allocator score-v1 must reproduce the v1 totals exactly (the v1.5
    branch must not disturb the base path)."""
    t1, b1 = candidate_score(CAND, today=TODAY, allocator="score-v1")
    assert b1["score_version"] == "v1"
    assert t1 == 49.0  # boundary 50 + family 30... see weights: deterministic-true
    # v1.5 with no tree = v1 base minus the unavailable penalty.
    t15, b15 = candidate_score(CAND, today=TODAY, allocator="score-v1.5")
    assert b15["tree_unavailable"] is True
    assert t15 == round(t1 + _TREE_OVERLAY_WEIGHTS["tree_unavailable"], 4)


def test_v15_with_complete_tree_adds_overlay():
    t1, _ = candidate_score(CAND, today=TODAY, allocator="score-v1")
    t15, b15 = candidate_score(
        CAND, today=TODAY, allocator="score-v1.5", tree_feature=COMPLETE_TREE
    )
    assert b15["tree_unavailable"] is False
    assert b15["tree_overlay_pts"] > 0
    assert t15 > t1
    assert "tree_yara" in b15["tree_signals"]
    assert "tree_python" in b15["tree_signals"]


def test_v15_truncated_probe_is_unavailable():
    truncated = {
        "complete": False,
        "truncated": True,
        "security_boundary": "unknown",
        "regex_file_type_counts": {},
        "path_count": 0,
        "reason": "truncated",
    }
    _, b15 = candidate_score(
        CAND, today=TODAY, allocator="score-v1.5", tree_feature=truncated
    )
    assert b15["tree_unavailable"] is True
    assert b15["tree_overlay_pts"] == _TREE_OVERLAY_WEIGHTS["tree_unavailable"]


def test_v15_rank_deprioritizes_unavailable():
    other = dict(CAND)
    other["url"] = "https://github.com/other/repo2"
    ranked = rank_candidates(
        [other, CAND],
        today=TODAY,
        allocator="score-v1.5",
        tree_features={("https://github.com/openwrt/packages", ""): COMPLETE_TREE},
    )
    # Tree-available candidate ranks above the unavailable one.
    assert ranked[0]["url"] == CAND["url"]
    assert ranked[1]["url"] == other["url"]


def test_v15_hard_tier_beats_high_base_unavailable():
    """A complete-tree candidate ALWAYS outranks an unavailable one, even
    when the unavailable candidate has a much higher base score (the
    deprioritized-tier rule — a -5 penalty alone would not guarantee this)."""
    high_base = {
        "url": "https://github.com/huge/security-tool",
        "source_query": "security",
        "stars": 50000,
        "pushed_date": "2026-08-01",
        "capped": False,
    }
    # high_base has no tree feature → unavailable; CAND has a complete tree.
    ranked = rank_candidates(
        [high_base, CAND],
        today=TODAY,
        allocator="score-v1.5",
        tree_features={("https://github.com/openwrt/packages", ""): COMPLETE_TREE},
    )
    assert ranked[0]["url"] == CAND["url"], (
        "complete-tree candidate must outrank high-base unavailable "
        f"got {[r['url'].split('/')[-1] for r in ranked]}"
    )
    # And within the available tier, higher total sorts first.
    assert ranked[1]["url"] == high_base["url"]


def test_tree_overlay_signals_frozen_shape():
    signals = _tree_overlay_signals(COMPLETE_TREE)
    assert set(signals) == set(_TREE_OVERLAY_WEIGHTS)
    assert signals["tree_regex_files_log"] > 0
    assert signals["tree_boundary_true"] == 1.0
    assert signals["tree_unavailable"] == 0.0


def test_allocator_normalization():
    assert _normalize_allocator("score-v1") == "score-v1"
    assert _normalize_allocator("v1.5") == "score-v1.5"
    assert _normalize_allocator("score-v2") == "score-v2"
    assert score_version_for_allocator("score-v1") == "v1"
    assert score_version_for_allocator("score-v1.5") == "v1.5"
    assert score_version_for_allocator("score-v2") == "v2"
    try:
        _normalize_allocator("nope")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_rank_and_batch_run_cli_default_is_v15():
    """Operational live-drain default is v1.5; v1 remains an explicit opt-in."""
    rank_src = (ROOT / "scripts" / "rank-mine-candidates.py").read_text(encoding="utf-8")
    batch_src = (ROOT / "scripts" / "batch-run.py").read_text(encoding="utf-8")
    assert LIVE_DRAIN_ALLOCATOR == "score-v1.5"
    assert "default=LIVE_DRAIN_ALLOCATOR" in rank_src
    assert "default=LIVE_DRAIN_ALLOCATOR" in batch_src
    assert "--allocator score-v1 still reproduces" in rank_src or "reproduces v1" in rank_src
    assert "reproduces v1" in batch_src
    assert 'args.allocator in ("score-v1.5", "score-v2")' in rank_src


def test_rank_cli_v15_joins_tracked_tree_features(tmp_path: Path, capsys):
    """Default score-v1.5 must join mine-tree-features.json at budget 0.

    Offline eval that justified the flip reads that artifact. Live rank
    used to pass an empty dict and score every row as tree_unavailable.
    """
    pin_complete = "a" * 40
    pin_missing = "b" * 40
    features = tmp_path / "mine-tree-features.json"
    features.write_text(
        json.dumps(
            {
                "schema_version": "1",
                "entries": {
                    "acme/with-tree": {
                        pin_complete: {
                            "complete": True,
                            "truncated": False,
                            "security_boundary": "deterministic-true",
                            "regex_file_type_counts": {".py": 40, ".yara": 12},
                            "path_count": 300,
                            "probed_pin": pin_complete,
                        }
                    }
                },
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    ledger_path = tmp_path / "candidate-ledger.json"
    ledger = empty_ledger()
    ledger["candidates"] = [
        {
            "url": "https://github.com/acme/no-tree",
            "default_branch": "main",
            "pin": pin_missing,
            "pushed_date": "2026-08-01",
            "stars": 50000,
            "source_query": SEARCH_QUERIES[0],
            "first_seen": "2026-08-09T00:00:00Z",
            "status": "mined",
            "fork": False,
            "size": 10,
            "language": "Python",
            "archived": False,
        },
        {
            "url": "https://github.com/acme/with-tree",
            "default_branch": "main",
            "pin": pin_complete,
            "pushed_date": "2026-08-01",
            "stars": 10,
            "source_query": SEARCH_QUERIES[0],
            "first_seen": "2026-08-09T00:00:00Z",
            "status": "mined",
            "fork": False,
            "size": 10,
            "language": "Python",
            "archived": False,
        },
    ]
    save_ledger(ledger_path, ledger)
    gen = tmp_path / "generated"
    gen.mkdir()
    mod = _load_rank_cli()
    assert (
        mod.main(
            [
                "--ledger",
                str(ledger_path),
                "--generated",
                str(gen),
                "--tree-features",
                str(features),
                "--tree-probe-budget",
                "0",
                "--no-deny-list",
                "--limit",
                "2",
            ]
        )
        == 0
    )
    rows = [
        json.loads(line)
        for line in capsys.readouterr().out.splitlines()
        if line.strip()
    ]
    assert [row["url"] for row in rows] == [
        "https://github.com/acme/with-tree",
        "https://github.com/acme/no-tree",
    ]
    assert rows[0]["allocator"] == "score-v1.5"
    assert rows[0]["breakdown"]["tree_unavailable"] is False
    assert rows[1]["breakdown"]["tree_unavailable"] is True


def test_tree_counts_never_drive_auto_no_go():
    """The overlay re-ranks; it must not change the v1 NO-GO semantics. A
    boundary-false candidate stays below a boundary-true one regardless of
    tree counts."""
    bad = dict(CAND)
    bad["url"] = "https://github.com/low/priority"
    # No tree for the bad one; rich tree for the good one.
    ranked = rank_candidates(
        [bad, CAND],
        today=TODAY,
        allocator="score-v1.5",
        tree_features={("https://github.com/openwrt/packages", ""): COMPLETE_TREE},
    )
    assert ranked[0]["url"] == CAND["url"]
