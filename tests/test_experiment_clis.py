"""Offline checks for the shared factorial experiment CLIs and judge prompt wrappers."""

from __future__ import annotations

import contextlib
import io
import json
import unittest
from unittest.mock import patch

from experiments.phase0.lbp import cli as p0_lbp
from experiments.phase0.mini_swe import cli as p0_swe
from experiments.phase1.lbp import cli as p1_lbp
from experiments.phase1.mini_swe import cli as p1_swe
from experiments.phase2.lbp import cli as p2_lbp
from experiments.phase2.mini_swe import cli as p2_swe
from mini_swe_agent_plus import mini_swe_judge_prompts as chat_prompts
from mini_swe_agent_plus_rlm import mini_swe_judge_prompts as rlm_prompts


class ExperimentCliTests(unittest.TestCase):
    def test_all_six_phase_clis_dry_run_cleanly(self):
        cases = [
            (p0_lbp, 4, ["prog", "--dry-run"]),
            (p0_swe, 4, ["prog", "--dry-run"]),
            (p1_lbp, 6, ["prog", "--dry-run"]),
            (p1_swe, 6, ["prog", "--dry-run"]),
            (p2_lbp, 6, ["prog", "--dry-run"]),
            (p2_lbp, 1, ["prog", "--dry-run", "--smoke"]),
            (p2_swe, 6, ["prog", "--dry-run"]),
        ]
        for module, expected_cells, argv in cases:
            with self.subTest(module=module.__name__, argv=argv):
                buf = io.StringIO()
                with patch("sys.argv", argv), contextlib.redirect_stdout(buf):
                    module.main()
                text = buf.getvalue()
                headers = [line for line in text.splitlines() if line.startswith("=== ")]
                self.assertEqual(len(headers), expected_cells)
                # Ensure each printed cell config parses as valid JSON.
                blocks = text.split("=== ")[1:]
                for block in blocks:
                    _, json_body = block.split(" ===\n", 1)
                    parsed = json.loads(json_body)
                    self.assertIn("env_id", parsed)
                    self.assertIn("env_args", parsed)

    def test_shared_swe_judge_prompts_preserve_harness_submission_lines(self):
        for mode in ("total_score", "single_criterion"):
            chat = chat_prompts.swe_judge_prompt_for_mode(mode)
            rlm = rlm_prompts.swe_judge_prompt_for_mode(mode)
            self.assertIn("final assistant message text", chat)
            self.assertIn("declared final answer", rlm)
            self.assertNotEqual(chat, rlm)
        with self.assertRaises(ValueError):
            chat_prompts.swe_judge_prompt_for_mode("invalid")  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
