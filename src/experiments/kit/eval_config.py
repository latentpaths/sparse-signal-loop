"""Shared Verifiers EvalConfig builder for factorial experiment cells."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from verifiers.types import EvalConfig

from experiments.common.client import build_client_config


def build_eval_config(
    spec: Any,
    *,
    env_id: str,
    env_args: dict[str, Any],
    cell_output_dir: Path,
) -> EvalConfig:
    """Build one Verifiers ``EvalConfig`` for a single factorial cell."""
    return EvalConfig(
        env_id=env_id,
        env_args=env_args,
        env_dir_path=spec.env_dir_path,
        output_dir=str(cell_output_dir.resolve()),
        model=spec.model,
        client_config=build_client_config(spec),
        sampling_args=dict(spec.sampling_args),
        num_examples=spec.num_examples,
        rollouts_per_example=spec.rollouts_per_example,
        max_concurrent=spec.max_concurrent,
        num_workers=spec.num_workers,
        max_retries=spec.max_retries,
        verbose=spec.verbose,
        debug=spec.debug,
        save_results=spec.save_results,
        state_columns=None,
        extra_env_kwargs={},
        disable_env_server=False,
        independent_scoring=False,
    )
