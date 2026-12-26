"""LLM judge prompts for the mini-swe-agent-plus environment."""

from __future__ import annotations

from sparse_signal_loop.swe_judge_prompts import JudgeFeedbackMode, build_swe_judge_prompt

IN_LOOP_JUDGE_INSTRUCTION_SUFFIX = """\n\n**In-loop judge:** When you submit with ``echo MINI_SWE_AGENT_FINAL_OUTPUT``, an LLM judge \
reviews your ``git diff`` (and any assistant text) against the task. If the first line of the judge response is NO, \
the tool output will include a ``--- Judge ---`` section with concise feedback — treat that as your guide, fix the \
code, and **submit again** with the same echo command. You can repeat until the judge accepts YES or you hit the \
wrong-submission limit. Leave enough turns before ``max_turns`` for at least one full reject→revise→resubmit cycle."""

_CHAT_SUBMISSION_LINE = "Agent submission (final assistant message text, if any, plus repository diff):"


def swe_judge_prompt_for_mode(mode: JudgeFeedbackMode) -> str:
    """Full judge template with ``{question}``, ``{answer}``, ``{response}`` placeholders."""
    return build_swe_judge_prompt(mode, submission_line=_CHAT_SUBMISSION_LINE)


SWE_SUBMISSION_JUDGE_PROMPT = swe_judge_prompt_for_mode("total_score")
