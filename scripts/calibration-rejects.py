#!/usr/bin/env python3
"""Measure compiler rejection categories over a frozen calibration inventory."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from regexproof.compiler import compile_pattern, compiler_source_fingerprint  # noqa: E402
from regexproof.compiler.re2 import ensure_built  # noqa: E402
from regexproof.mine.calibration import (  # noqa: E402
    CalibrationError,
    _dogfood_module,
    _extractor_exts_for_family,
    _records_for_family,
    _strict_load,
    build_closeout,
    dumps,
    saturation_envelope,
    validate_artifact,
)
from regexproof.mine.saturation import build_report  # noqa: E402

MAX_LENGTH = 256
DEFAULT_DOMAIN = "ascii"
OPERATIONAL = {"helper-unavailable", "timeout", "z3-exception", "value-error"}


def command(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.check_output(args, cwd=cwd, text=True, timeout=30).strip()


@lru_cache(maxsize=4096)
def compile_outcome(settings: str) -> tuple[str, str]:
    kwargs = json.loads(settings)
    attempts = 1
    while True:
        try:
            compiled = compile_pattern(**kwargs, max_length=MAX_LENGTH)
        except OSError:
            reason = "helper-process-error"
        else:
            if compiled.encodable:
                return "encodable", {True: "exact", False: "inexact", None: "unspecified"}[compiled.mirror_exact]
            reason = compiled.unencodable_reason or "missing-reject-reason"
            if reason not in OPERATIONAL and compiled.unencodable_reason is not None:
                return "compiler_rejections", reason
        if attempts == 2:
            return "operational_failures", reason
        attempts += 1


def measure_repo(checkout: Path, observation: dict) -> dict:
    repo_id = observation["repo_id"]
    family = observation["dialect_family"]
    if command("git", "rev-parse", "HEAD", cwd=checkout) != observation["pin"]:
        raise CalibrationError(f"{repo_id}: checkout does not match the manifest pin")
    if command("git", "status", "--porcelain", "--untracked-files=all", cwd=checkout):
        raise CalibrationError(f"{repo_id}: checkout is dirty")

    dogfood = _dogfood_module()
    scan = dogfood.extract_repo(
        repo_id, str(checkout), dir_mode=True, exts=_extractor_exts_for_family(family)
    )
    if scan.oversized_files:
        raise CalibrationError(f"{repo_id}: inventory skipped oversized files")
    records = _records_for_family(observation, scan.records)
    identities = [list(dogfood._ident_of(record, canon_pat=True)) for record in records]
    if identities != observation["canonical_ids"]:
        raise CalibrationError(f"{repo_id}: ordered identities differ from the frozen inventory")

    mirror_certification: Counter = Counter()
    counts: dict[str, Counter] = {
        category: Counter()
        for category in ("compiler_rejections", "extractor_pre_rejections", "operational_failures")
    }
    for record in records:
        if reason := record.get("unencodable_reason"):
            counts["extractor_pre_rejections"][reason] += 1
            continue
        category, reason = compile_outcome(json.dumps({
            "pattern": record["pattern"],
            "flags": record.get("flags") or "",
            "dialect": record["dialect"],
            "call_kind": record["call_kind"],
            "domain": record.get("domain") or DEFAULT_DOMAIN,
            "shell_flags": record.get("shell_flags"),
        }, sort_keys=True))
        if category == "encodable":
            mirror_certification[reason] += 1
        else:
            counts[category][reason] += 1

    print(f"{repo_id}: accounted for {len(records)} sites", file=sys.stderr, flush=True)
    return {
        **{key: observation[key] for key in ("repo_id", "pin", "dialect_family", "sites")},
        "encodable": sum(mirror_certification.values()),
        "mirror_certification": dict(mirror_certification),
        **{category: dict(histogram) for category, histogram in counts.items()},
    }


def reduce_results(observations: list[dict], rows: list[dict], prefix_size: int) -> tuple[dict, dict]:
    if len(rows) != len(observations):
        raise CalibrationError("repository results must cover the frozen inventory")
    buckets: dict[str, list[str]] = {}
    families: dict[str, dict] = defaultdict(lambda: {"first_seen": {}, "sites": 0, "repos": 0})
    for index, (expected, row) in enumerate(zip(observations, rows)):
        for key in ("repo_id", "pin", "dialect_family", "sites"):
            if row[key] != expected[key]:
                raise CalibrationError(f"result {index} differs from the frozen inventory")
        counts = row["encodable"] + sum(
            sum(row[key].values())
            for key in ("compiler_rejections", "extractor_pre_rejections", "operational_failures")
        )
        if counts != row["sites"]:
            raise CalibrationError(f"{row['repo_id']}: incomplete site counts")
        family = families[row["dialect_family"]]
        family["sites"] += row["sites"]
        family["repos"] += 1
        first_seen = family["first_seen"]
        novel = sorted(set(row["compiler_rejections"]) - first_seen.keys())
        for reason in novel:
            first_seen[reason] = {
                "repo_id": row["repo_id"],
                "manifest_position": index + 1,
                "segment": "prefix" if index < prefix_size else "increment",
            }
        buckets[row["repo_id"]] = novel
        row["new_reject_buckets"] = novel
    return buckets, dict(families)


def toolchain() -> dict:
    import z3

    go_helper = ensure_built()
    for dialect in ("ecma", "re2", "py_re", "posix-shell"):
        category, reason = compile_outcome(json.dumps({"pattern": "abc", "dialect": dialect}))
        if category != "encodable":
            raise CalibrationError(f"{dialect}: compile preflight failed ({reason})")
    regexpp_path = ROOT / "helpers/ecma/node_modules/regexpp/package.json"
    return {
        "revision": command("git", "rev-parse", "HEAD"),
        "compiler_fingerprint": compiler_source_fingerprint(),
        "runner_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "python": sys.version.split()[0],
        "z3": z3.get_version_string(),
        "z3_package": version("z3-solver"),
        "node": command("node", "--version"),
        "regexpp": _strict_load(regexpp_path)["version"],
        "go_helper_build": command("go", "version", str(go_helper)).split(": ", 1)[1],
        "go_helper_sha256": sha256(go_helper.read_bytes()).hexdigest(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--prefix-manifest", required=True, type=Path)
    parser.add_argument("--conversion-report", type=Path, help="optional checkpoint report bound to this cohort")
    parser.add_argument("--checkout-root", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--jobs", default=6, type=int)
    args = parser.parse_args()
    if not 1 <= args.jobs <= 8:
        parser.error("--jobs must be in [1, 8]")
    if args.output_dir.resolve() == args.inventory.resolve().parent:
        parser.error("--output-dir must differ from the frozen inventory directory")

    from regexproof.mine.calibration import load_manifest

    inventory = validate_artifact(_strict_load(args.inventory))
    conversion_report = _strict_load(args.conversion_report) if args.conversion_report else None
    if conversion_report is not None:
        for key in ("cohort_id", "manifest_digest"):
            if not isinstance(conversion_report, dict) or conversion_report.get(key) != inventory[key]:
                raise CalibrationError(f"conversion report {key} does not match the frozen inventory")
    observations = inventory["observations"]
    repositories = inventory["cohort"]["repos"]
    prefix = load_manifest(args.prefix_manifest)["repos"]
    if inventory["failures"] or len(observations) != len(repositories):
        raise CalibrationError("input must be a complete frozen inventory")
    if not 0 < len(prefix) < len(repositories) or prefix != repositories[:len(prefix)]:
        raise CalibrationError("prefix manifest does not match the frozen cohort prefix")
    versions = toolchain()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        futures = [
            pool.submit(measure_repo, args.checkout_root / row["repo_id"].replace("/", "--"), row)
            for row in observations
        ]
        rows = [future.result() for future in futures]
    buckets, families = reduce_results(observations, rows, len(prefix))
    complete = all(not row["operational_failures"] for row in rows)
    report = {
        "schema_version": "1",
        "cohort_id": inventory["cohort_id"],
        "manifest_digest": inventory["manifest_digest"],
        "inventory_sha256": sha256(args.inventory.read_bytes()).hexdigest(),
        "toolchain": versions,
        "settings": {
            "max_length": MAX_LENGTH,
            "default_domain": DEFAULT_DOMAIN,
            "inline_flag_lift": False,
            "operational_attempts": 2,
        },
        "complete": complete,
        "prefix_repositories": len(prefix),
        "families": families,
        "repositories": rows,
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "compiler-rejections.json").write_text(dumps(report), encoding="utf-8")
    if not complete:
        print("Operational failures prevented a saturation report.", file=sys.stderr)
        return 1
    (args.output_dir / "reject-buckets.json").write_text(dumps(buckets), encoding="utf-8")
    for observation in observations:
        observation["new_reject_buckets"] = buckets[observation["repo_id"]]
    saturation = build_report(saturation_envelope(inventory))
    closeout = build_closeout(inventory, conversion_report=conversion_report)
    for name, data in (("saturation-report", saturation), ("closeout", closeout)):
        (args.output_dir / f"{name}.json").write_text(dumps(data), encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except CalibrationError as error:
        raise SystemExit(str(error)) from error
