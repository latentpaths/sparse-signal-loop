from __future__ import annotations

import argparse
from pathlib import Path

from experiments.kit.cli import add_common_args, add_mini_swe_args, mini_swe_spec_kwargs, run_experiment_cli
from experiments.phase0.schema import Phase0Cell

from .env_args import build_env_args, env_id_for_cell
from .schema import MiniSwePhase0Spec


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=(
            "Phase 0 (mini SWE): 2×2 — (total_score vs single_criterion) × "
            "(mini-swe-agent-plus vs mini-swe-agent-plus-rlm). "
            "Writes summary.json and REPORT.md under the run directory."
        ),
    )
    add_common_args(
        p,
        default_max_concurrent=1,
        cells_help="Comma-separated slugs (e.g. chat__total_score,rlm__single_criterion). Default: full 2×2.",
        run_root_default_hint="outputs/experiments/phase0/mini_swe/<UTC timestamp>",
    )
    add_mini_swe_args(p)
    return p


def main() -> None:
    args = _build_parser().parse_args()
    spec = MiniSwePhase0Spec(**mini_swe_spec_kwargs(args))
    run_experiment_cli(
        args,
        spec,
        cells=Phase0Cell.factorial_design(),
        env_module_names=("mini_swe_agent_plus", "mini_swe_agent_plus_rlm"),
        experiment_path_key="phase0/mini_swe",
        dry_run_dir=Path(".phase0_dry_run_msap"),
        env_id_for_cell=env_id_for_cell,
        build_env_args=build_env_args,
        completion_banner="Phase 0 (mini SWE) run directory",
    )


if __name__ == "__main__":
    main()
