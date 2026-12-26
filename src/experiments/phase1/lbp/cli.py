from __future__ import annotations

import argparse
from pathlib import Path

from experiments.kit.cli import add_common_args, add_lbp_args, lbp_spec_kwargs, run_experiment_cli
from experiments.phase1.schema import Phase1Cell

from .env_args import build_env_args, env_id_for_cell
from .schema import Phase1LbpSpec


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=(
            "Phase 1 (LongBench-Pro): fixed slice + working-memory scaffolding. "
            "6-cell grid: (chat vs RLM) × (total_score vs single_criterion judge feedback) "
            "with chat memory on chat harness; RLM adds mem_chat vs mem_repl_files."
        ),
    )
    add_common_args(
        p,
        default_max_concurrent=2,
        cells_help=(
            "Comma-separated slugs (default: all 6). Example: "
            "chat__total_score__mem_chat,rlm__total_score__mem_repl_files"
        ),
        run_root_default_hint="outputs/experiments/phase1/lbp/<UTC timestamp>",
    )
    add_lbp_args(p, token_length_help="Passed to env; slice still pins 32k when phase1_slice")
    p.add_argument(
        "--no-phase1-slice",
        action="store_true",
        help="Disable env phase1_slice (no T6.1 @ 32k default pinning)",
    )
    return p


def main() -> None:
    args = _build_parser().parse_args()
    spec = Phase1LbpSpec(**lbp_spec_kwargs(args), phase1_slice=not args.no_phase1_slice)
    run_experiment_cli(
        args,
        spec,
        cells=Phase1Cell.factorial_design(),
        env_module_names=("longbenchpro", "longbenchpro_rlm"),
        experiment_path_key="phase1/lbp",
        dry_run_dir=Path(".phase1_dry_run_lbp"),
        env_id_for_cell=env_id_for_cell,
        build_env_args=build_env_args,
        completion_banner="Phase 1 (LBP) run directory",
    )


if __name__ == "__main__":
    main()
