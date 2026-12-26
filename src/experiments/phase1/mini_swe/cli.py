from __future__ import annotations

import argparse
from pathlib import Path

from experiments.kit.cli import add_common_args, add_mini_swe_args, mini_swe_spec_kwargs, run_experiment_cli
from experiments.phase1.schema import Phase1Cell

from .env_args import build_env_args, env_id_for_cell
from .schema import Phase1MiniSweSpec


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=(
            "Phase 1 (mini SWE): same 6-cell grid as Phase 1 LBP on mini-swe-agent-plus envs. "
            "Uses ``phase1_slice`` (django-only default on swebench-style datasets), "
            "``phase1_working_memory``, and optional ``only_repos``."
        ),
    )
    add_common_args(
        p,
        default_max_concurrent=1,
        cells_help="Comma-separated slugs (default: all 6). See experiments.phase1.schema.Phase1Cell.factorial_design.",
        run_root_default_hint="outputs/experiments/phase1/mini_swe/<UTC timestamp>",
    )
    add_mini_swe_args(p, include_only_repos=True)
    p.add_argument(
        "--no-phase1-slice",
        action="store_true",
        help="Disable env phase1_slice (no default django-only filter on swebench datasets)",
    )
    return p


def main() -> None:
    args = _build_parser().parse_args()
    spec = Phase1MiniSweSpec(
        **mini_swe_spec_kwargs(args, include_only_repos=True),
        phase1_slice=not args.no_phase1_slice,
    )
    run_experiment_cli(
        args,
        spec,
        cells=Phase1Cell.factorial_design(),
        env_module_names=("mini_swe_agent_plus", "mini_swe_agent_plus_rlm"),
        experiment_path_key="phase1/mini_swe",
        dry_run_dir=Path(".phase1_dry_run_msap"),
        env_id_for_cell=env_id_for_cell,
        build_env_args=build_env_args,
        completion_banner="Phase 1 (mini SWE) run directory",
    )


if __name__ == "__main__":
    main()
