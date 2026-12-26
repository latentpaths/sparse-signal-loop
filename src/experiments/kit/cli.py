"""Shared argparse builders and dry-run/execution driver for phase CLIs."""

from __future__ import annotations

import argparse
import asyncio
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any, TypeVar

from verifiers import setup_logging
from verifiers.utils.eval_utils import get_log_level

from experiments.kit.cells import parse_cell_filter
from experiments.kit.eval_config import build_eval_config
from experiments.kit.runner import run_factorial_experiment

T = TypeVar("T")

MINI_SWE_DATASETS = [
    "R2E-Gym/R2E-Gym-Subset",
    "SWE-bench/SWE-bench_Verified",
    "PrimeIntellect/SWE-Bench-Verified-Quick",
]


def add_common_args(
    parser: argparse.ArgumentParser,
    *,
    default_max_concurrent: int,
    cells_help: str,
    run_root_default_hint: str,
) -> None:
    """Register CLI flags common to every phase and benchmark."""
    parser.add_argument("--model", "-m", default="openai/gpt-4.1-mini", help="Policy model id")
    parser.add_argument("--judge-model", default="openai/gpt-4.1-mini", help="Judge model id")
    parser.add_argument("--num-examples", "-n", type=int, default=5)
    parser.add_argument("--rollouts-per-example", "-r", type=int, default=1)
    parser.add_argument("--max-concurrent", "-c", type=int, default=default_max_concurrent)
    parser.add_argument(
        "--num-workers",
        "-w",
        default="auto",
        help='Env server workers (positive int or "auto")',
    )
    parser.add_argument("--dataset-start-index", type=int, default=0)
    parser.add_argument("--max-judge-submissions", type=int, default=8)
    parser.add_argument("--env-dir-path", default="./environments")
    parser.add_argument("--api-key-var", default="PRIME_API_KEY")
    parser.add_argument("--api-base-url", default="https://api.pinference.ai/api/v1")
    parser.add_argument(
        "--sampling-args",
        type=json.loads,
        default=None,
        help='Policy sampling JSON, e.g. \'{"temperature": 0.2, "max_tokens": 4096}\'',
    )
    parser.add_argument("--cells", default=None, help=cells_help)
    parser.add_argument(
        "--run-root",
        type=Path,
        default=None,
        help=f"Run directory (default: {run_root_default_hint})",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print EvalConfig JSON per cell and exit")
    parser.add_argument("--verbose", "-v", action="store_true")
    parser.add_argument("--no-debug", action="store_true", help="Disable verifiers debug logging for eval")
    parser.add_argument("--no-save-results", action="store_true")


def add_lbp_args(parser: argparse.ArgumentParser, *, token_length_help: str | None = None) -> None:
    """Register LongBench-Pro dataset and turn flags."""
    parser.add_argument("--seed", type=int, default=42, help="Dataset shuffle seed when --shuffle is set")
    parser.add_argument("--no-seed", action="store_true", help="Pass seed=None to envs")
    parser.add_argument("--shuffle", action="store_true", help="Shuffle dataset with --seed")
    parser.add_argument("--language", default="English")
    parser.add_argument("--token-length", default="all", help=token_length_help)
    parser.add_argument("--difficulty", default="all")
    parser.add_argument("--max-turns-chat", type=int, default=8)
    parser.add_argument("--max-turns-rlm", type=int, default=30)


def add_mini_swe_args(parser: argparse.ArgumentParser, *, include_only_repos: bool = False) -> None:
    """Register mini-SWE dataset and sandbox flags."""
    parser.add_argument(
        "--dataset-name",
        default="PrimeIntellect/SWE-Bench-Verified-Quick",
        choices=MINI_SWE_DATASETS,
        help="HF dataset for SWE tasks",
    )
    parser.add_argument(
        "--max-turns",
        type=int,
        default=80,
        help="Agent turns per rollout (use 80+ with in-loop judge)",
    )
    parser.add_argument(
        "--filter-repos",
        default=None,
        help="Comma-separated repo names to exclude from the dataset",
    )
    if include_only_repos:
        parser.add_argument(
            "--only-repos",
            default=None,
            help="Comma-separated repo allow-list (overrides default django slice when phase1_slice is on)",
        )
    parser.add_argument("--allow-git", action="store_true")
    parser.add_argument(
        "--no-skip-swebench-install",
        action="store_true",
        help="Only affects the non-RLM env: run full swebench install (slower)",
    )


def parse_csv_list(raw: str | None) -> list[str] | None:
    if not raw:
        return None
    return [s.strip() for s in raw.split(",") if s.strip()]


def common_spec_kwargs(args: argparse.Namespace) -> dict[str, Any]:
    return {
        "model": args.model,
        "judge_model": args.judge_model,
        "num_examples": args.num_examples,
        "rollouts_per_example": args.rollouts_per_example,
        "max_concurrent": args.max_concurrent,
        "num_workers": int(args.num_workers) if args.num_workers.isdigit() else args.num_workers,
        "dataset_start_index": args.dataset_start_index,
        "max_judge_submissions": args.max_judge_submissions,
        "env_dir_path": args.env_dir_path,
        "api_key_var": args.api_key_var,
        "api_base_url": args.api_base_url,
        "sampling_args": args.sampling_args or {},
        "verbose": args.verbose,
        "debug": not args.no_debug,
        "save_results": not args.no_save_results,
    }


def lbp_spec_kwargs(args: argparse.Namespace) -> dict[str, Any]:
    return {
        **common_spec_kwargs(args),
        "seed": None if args.no_seed else args.seed,
        "shuffle": args.shuffle,
        "language": args.language,
        "token_length": args.token_length,
        "difficulty": args.difficulty,
        "max_turns_chat": args.max_turns_chat,
        "max_turns_rlm": args.max_turns_rlm,
    }


def mini_swe_spec_kwargs(args: argparse.Namespace, *, include_only_repos: bool = False) -> dict[str, Any]:
    kwargs: dict[str, Any] = {
        **common_spec_kwargs(args),
        "dataset_name": args.dataset_name,
        "max_turns": args.max_turns,
        "filter_repos": parse_csv_list(args.filter_repos),
        "allow_git": args.allow_git,
        "skip_swebench_install": not args.no_skip_swebench_install,
    }
    if include_only_repos:
        kwargs["only_repos"] = parse_csv_list(args.only_repos)
    return kwargs


def run_experiment_cli(
    args: argparse.Namespace,
    spec: Any,
    *,
    cells: list[T],
    env_module_names: tuple[str, ...],
    experiment_path_key: str,
    dry_run_dir: Path,
    env_id_for_cell: Callable[[T], str],
    build_env_args: Callable[[T, Any], dict[str, Any]],
    completion_banner: str,
) -> None:
    """Handle logging, --dry-run config dump, or full async factorial execution."""
    if args.verbose:
        setup_logging(get_log_level(True))

    if args.dry_run:
        for cell in parse_cell_filter(args.cells, cells):
            cfg = build_eval_config(
                spec,
                env_id=env_id_for_cell(cell),
                env_args=build_env_args(cell, spec),
                cell_output_dir=dry_run_dir / cell.slug(),  # type: ignore[attr-defined]
            )
            print(f"=== {cell.slug()} ===")  # type: ignore[attr-defined]
            print(cfg.model_dump_json(indent=2))
        return

    asyncio.run(
        run_factorial_experiment(
            spec,
            env_module_names=env_module_names,
            cells=cells,
            experiment_path_key=experiment_path_key,
            env_id_for_cell=env_id_for_cell,
            build_env_args=build_env_args,
            completion_banner=completion_banner,
            run_root=args.run_root,
            cells_filter=args.cells,
        )
    )
