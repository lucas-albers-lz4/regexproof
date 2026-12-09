#!/usr/bin/env python3
"""Classify inexact Python mirrors on a complete, pinned calibration inventory."""

import argparse
import hashlib
from collections import Counter
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from regexproof.compiler import compile_pattern, compiler_source_fingerprint  # noqa: E402
from regexproof.mine.calibration import (  # noqa: E402
    CalibrationError,
    _dogfood_module,
    _git_head,
    _records_for_family,
    _scan_family,
    _strict_load,
    dumps,
    validate_artifact,
)


def collect(
    inventory_path: Path, checkout_root: Path, *, sole_reason_sites: str | None = None
) -> dict:
    artifact = validate_artifact(_strict_load(inventory_path))
    if artifact["failures"] or len(artifact["observations"]) != len(artifact["cohort"]["repos"]):
        raise CalibrationError("the frozen inventory must be complete")
    dogfood = _dogfood_module()
    totals = Counter()
    reasons = Counter()
    sole_reason_by_call_kind: dict[str, Counter] = {}
    repositories = []
    sites = []
    for expected in artifact["observations"]:
        if expected["dialect_family"] != "py_re":
            continue
        repo_id = expected["repo_id"]
        checkout = checkout_root / repo_id.replace("/", "--")
        if _git_head(checkout) != expected["pin"]:
            raise CalibrationError(f"{repo_id}: checkout does not match its inventory pin")
        status = subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=checkout,
            timeout=30,
        )
        if status:
            raise CalibrationError(f"{repo_id}: checkout is dirty")
        scan = _scan_family(dogfood, expected, checkout)
        records = _records_for_family(expected, scan.records)
        identities = [list(dogfood._ident_of(record, canon_pat=True)) for record in records]
        if scan.oversized_files or identities != expected["canonical_ids"]:
            raise CalibrationError(f"{repo_id}: site identities differ from the frozen inventory")
        counts = Counter()
        combinations = Counter()
        for index, row in enumerate(records):
            if row.get("unencodable_reason"):
                counts["extractor_pre_rejected"] += 1
                continue
            compiled = compile_pattern(
                row["pattern"],
                row.get("flags") or "",
                row["dialect"],
                row["call_kind"],
                domain=row.get("domain") or "ascii",
            )
            if not compiled.encodable:
                if compiled.unencodable_reason in {
                    "timeout",
                    "helper-unavailable",
                    "z3-exception",
                    "value-error",
                }:
                    raise CalibrationError(f"{repo_id}: {compiled.unencodable_reason}")
                counts["compiler_rejected"] += 1
                continue
            categories = (compiled.meta or {}).get("inexact_reasons") or []
            if compiled.mirror_exact is True:
                counts["exact"] += 1
            elif compiled.mirror_exact is False and categories:
                counts["inexact"] += 1
                combinations[" + ".join(categories)] += 1
                reasons.update(categories)
                if len(categories) == 1:
                    sole_reason_by_call_kind.setdefault(categories[0], Counter())[
                        row["call_kind"]
                    ] += 1
                if sole_reason_sites is not None and categories == [sole_reason_sites]:
                    sites.append(
                        {
                            "repo_id": repo_id,
                            "pin": expected["pin"],
                            "inventory_index": index,
                            "file": row["file"],
                            "line": row["line"],
                            "column": row["column"],
                            "call_kind": row["call_kind"],
                        }
                    )
            else:
                raise CalibrationError(f"{repo_id}: compiler did not explain mirror exactness")
        totals.update(counts)
        repositories.append(
            {
                "repo_id": repo_id,
                "pin": expected["pin"],
                "counts": dict(counts),
                "inexact_reason_combinations": dict(combinations),
            }
        )
    report = {
        "schema_version": "1",
        "cohort_id": artifact["cohort_id"],
        "inventory_sha256": hashlib.sha256(inventory_path.read_bytes()).hexdigest(),
        "manifest_digest": artifact["manifest_digest"],
        "compiler_fingerprint": compiler_source_fingerprint(),
        "python_version": sys.version.split()[0],
        "counts": dict(totals),
        "inexact_reasons_by_site": dict(reasons),
        "sole_reason_by_call_kind": sole_reason_by_call_kind,
        "repositories": repositories,
    }

    if sole_reason_sites is not None:
        report["site_reason"] = sole_reason_sites
        report["sites_with_sole_reason"] = sites
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--checkout-root", required=True, type=Path)
    parser.add_argument(
        "--sole-reason-sites",
        metavar="REASON",
        help="include pinned source locations where REASON is the only exactness limitation",
    )
    args = parser.parse_args()
    try:
        print(
            dumps(
                collect(
                    args.inventory, args.checkout_root, sole_reason_sites=args.sole_reason_sites
                )
            ),
            end="",
        )
    except (CalibrationError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
