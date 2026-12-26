"""LLM judge prompts for the mini-swe-agent-plus-rlm environment."""

from __future__ import annotations

from sparse_signal_loop.swe_judge_prompts import JudgeFeedbackMode, build_swe_judge_prompt

REPL_IN_LOOP_JUDGE_INSTRUCTION_SUFFIX = """\n\n**In-loop judge:** Setting ``answer[\"ready\"] = True`` (or ``RLM_READY=1`` in bash) \
submits your current ``answer[\"content\"]`` plus ``git diff`` to an LLM judge. If the judge says NO, the REPL output \
includes a ``--- Judge ---`` block with feedback — revise in the REPL (edits, tests), then set ``ready`` again. Repeat \
until YES or you exhaust wrong submissions. Budget root turns so you can still recover after at least one rejection."""

_REPL_DECLARED_ANSWER_SUBMISSION_LINE = "Agent submission (declared final answer plus repository diff):"


def swe_judge_prompt_for_mode(mode: JudgeFeedbackMode) -> str:
    """Full judge template with ``{question}``, ``{answer}``, ``{response}`` placeholders."""
    return build_swe_judge_prompt(mode, submission_line=_REPL_DECLARED_ANSWER_SUBMISSION_LINE)


SWE_SUBMISSION_JUDGE_PROMPT = swe_judge_prompt_for_mode("total_score")
