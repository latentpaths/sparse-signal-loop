from __future__ import annotations

import argparse
from pathlib import Path

from experiments.kit.cli import add_common_args, add_lbp_args, lbp_spec_kwargs, run_experiment_cli
from experiments.phase2.schema import Phase2Cell

from .env_args import build_env_args, env_id_for_cell
from .schema import Phase2LbpSpec


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=(
            "Phase 2 (LongBench-Pro): self-improving harness — RLM maintains ``SKILL.md`` in the sandbox; "
            "chat baselines use the same in-loop judge feedback without a file, or ``<phase2_skill>`` reinject. "
            "Six cells: (rlm_skill_file | chat_no_file | chat_system_reinject) × (total_score | single_criterion)."
        ),
    )
    add_common_args(
        p,
        default_max_concurrent=2,
        cells_help=(
            "Comma-separated slugs (default: all 6). Example: "
            "rlm__total_score__rlm_skill_file,chat__single_criterion__chat_system_reinject"
        ),
        run_root_default_hint="outputs/experiments/phase2/lbp/<UTC timestamp>",
    )
    add_lbp_args(p, token_length_help="Passed to env; slice still pins 32k when phase1_slice")
    p.add_argument(
        "--phase2-skill-max-chars",
        type=int,
        default=6000,
        help="Soft cap (prompt + seed SKILL.md); reinjected chat skill is truncated to this length",
    )
    p.add_argument(
        "--no-phase1-slice",
        action="store_true",
        help="Disable env phase1_slice (no T6.1 @ 32k default pinning)",
    )
    p.add_argument(
        "--smoke",
        action="store_true",
        help=(
            "Fast 1×1 smoke preset: num_examples=1, rollouts=1, max_concurrent=1, num_workers=1, "
            "fewer turns/submissions, smaller skill cap, beefier RLM sandbox defaults."
        ),
    )
    p.add_argument("--rlm-sandbox-cpu", type=int, default=None, help="RLM only: sandbox_cpu_cores")
    p.add_argument("--rlm-sandbox-memory-gb", type=int, default=None, help="RLM only: sandbox_memory_gb")
    p.add_argument("--rlm-sandbox-disk-gb", type=int, default=None, help="RLM only: sandbox_disk_size_gb")
    p.add_argument("--rlm-sandbox-timeout-minutes", type=int, default=None, help="RLM only: sandbox_timeout_minutes")
    p.add_argument("--rlm-code-exec-timeout", type=int, default=None, help="RLM only: code_execution_timeout")
    p.add_argument("--rlm-sub-llm-max-turns", type=int, default=None, help="RLM only: sub_llm_max_turns")
    return p


def _apply_smoke_preset(args: argparse.Namespace) -> None:
    args.num_examples = 1
    args.rollouts_per_example = 1
    args.max_concurrent = 1
    args.num_workers = "1"
    args.max_turns_chat = 4
    args.max_turns_rlm = 10
    args.max_judge_submissions = 2
    args.phase2_skill_max_chars = min(args.phase2_skill_max_chars, 2500)
    if not args.cells:
        args.cells = "chat__total_score__chat_no_file"
    defaults = {
        "rlm_sandbox_cpu": 4,
        "rlm_sandbox_memory_gb": 8,
        "rlm_sandbox_disk_gb": 8,
        "rlm_sandbox_timeout_minutes": 45,
        "rlm_code_exec_timeout": 60,
        "rlm_sub_llm_max_turns": 3,
    }
    for attr, value in defaults.items():
        if getattr(args, attr) is None:
            setattr(args, attr, value)


def main() -> None:
    args = _build_parser().parse_args()
    if args.smoke:
        _apply_smoke_preset(args)
    spec = Phase2LbpSpec(
        **lbp_spec_kwargs(args),
        phase1_slice=not args.no_phase1_slice,
        phase2_skill_max_chars=args.phase2_skill_max_chars,
        rlm_sandbox_cpu_cores=args.rlm_sandbox_cpu,
        rlm_sandbox_memory_gb=args.rlm_sandbox_memory_gb,
        rlm_sandbox_disk_size_gb=args.rlm_sandbox_disk_gb,
        rlm_sandbox_timeout_minutes=args.rlm_sandbox_timeout_minutes,
        rlm_code_execution_timeout=args.rlm_code_exec_timeout,
        rlm_sub_llm_max_turns=args.rlm_sub_llm_max_turns,
    )
    run_experiment_cli(
        args,
        spec,
        cells=Phase2Cell.factorial_design(),
        env_module_names=("longbenchpro", "longbenchpro_rlm"),
        experiment_path_key="phase2/lbp",
        dry_run_dir=Path(".phase2_dry_run_lbp"),
        env_id_for_cell=env_id_for_cell,
        build_env_args=build_env_args,
        completion_banner="Phase 2 (LBP) run directory",
    )


if __name__ == "__main__":
    main()
