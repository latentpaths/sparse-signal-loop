from __future__ import annotations

import argparse
from pathlib import Path

from experiments.kit.cli import add_common_args, add_mini_swe_args, mini_swe_spec_kwargs, run_experiment_cli
from experiments.phase2.schema import Phase2Cell

from .env_args import build_env_args, env_id_for_cell
from .schema import Phase2MiniSweSpec


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=(
            "Phase 2 (mini SWE): self-improving skill harness arms (Phase2Cell) on mini-swe-agent-plus envs. "
            "Six cells: (rlm_skill_file | chat_no_file | chat_system_reinject) × (total_score | single_criterion)."
        ),
    )
    add_common_args(
        p,
        default_max_concurrent=1,
        cells_help=(
            "Comma-separated slugs (default: all 6). Example: "
            "rlm__total_score__rlm_skill_file,chat__single_criterion__chat_system_reinject"
        ),
        run_root_default_hint="outputs/experiments/phase2/mini_swe/<UTC timestamp>",
    )
    add_mini_swe_args(p, include_only_repos=True)
    p.add_argument(
        "--phase2-skill-max-chars",
        type=int,
        default=6000,
        help="Soft cap (prompted; reinject baseline truncates to this length)",
    )
    p.add_argument(
        "--no-phase1-slice",
        action="store_true",
        help="Disable env phase1_slice (no default django-only filtering on swebench datasets)",
    )
    return p


def main() -> None:
    args = _build_parser().parse_args()
    spec = Phase2MiniSweSpec(
        **mini_swe_spec_kwargs(args, include_only_repos=True),
        phase1_slice=not args.no_phase1_slice,
        phase2_skill_max_chars=args.phase2_skill_max_chars,
    )
    run_experiment_cli(
        args,
        spec,
        cells=Phase2Cell.factorial_design(),
        env_module_names=("mini_swe_agent_plus", "mini_swe_agent_plus_rlm"),
        experiment_path_key="phase2/mini_swe",
        dry_run_dir=Path(".phase2_dry_run_msap"),
        env_id_for_cell=env_id_for_cell,
        build_env_args=build_env_args,
        completion_banner="Phase 2 (mini SWE) run directory",
    )


if __name__ == "__main__":
    main()
