from __future__ import annotations

import argparse
from pathlib import Path

from experiments.kit.cli import add_common_args, add_lbp_args, lbp_spec_kwargs, run_experiment_cli
from experiments.phase0.schema import Phase0Cell, Phase0Spec

from .env_args import build_env_args, env_id_for_cell


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=(
            "Phase 0: LongBench-Pro 2×2 — (total_score vs single_criterion) × (chat vs RLM). "
            "Envs are pulled in via repo `pyproject.toml` path deps (`uv sync`)."
        ),
    )
    add_common_args(
        p,
        default_max_concurrent=2,
        cells_help="Comma-separated slugs to run only (e.g. chat__total_score,rlm__single_criterion). Default: full 2×2.",
        run_root_default_hint="outputs/experiments/phase0/lbp/<UTC timestamp>",
    )
    add_lbp_args(p)
    return p


def main() -> None:
    args = _build_parser().parse_args()
    spec = Phase0Spec(**lbp_spec_kwargs(args))
    run_experiment_cli(
        args,
        spec,
        cells=Phase0Cell.factorial_design(),
        env_module_names=("longbenchpro", "longbenchpro_rlm"),
        experiment_path_key="phase0/lbp",
        dry_run_dir=Path(".phase0_dry_run_lbp"),
        env_id_for_cell=env_id_for_cell,
        build_env_args=build_env_args,
        completion_banner="Phase 0 run directory",
    )


if __name__ == "__main__":
    main()
