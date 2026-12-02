"""Rubric-based evaluation for completed negotiation sessions."""

import json
import re
import unicodedata

from llm_client import create_response


CRITERIA = {
    "Clarity": "Clear goals, positions and reasoning; concise, professional wording; unambiguous offers.",
    "Active Listening": "Acknowledging concerns, asking relevant questions, paraphrasing, and referring to earlier points.",
    "Trade-off Management": "Identifying priorities, offering give-and-take, bundling issues, avoiding needless concessions, and creating options.",
    "Outcome Quality": "How favourable, realistic, and sustainable the final outcome is against the user's objective and scenario.",
}

EVALUATION_SCHEMA = {
    "type": "object",
    "properties": {
        "outcome": {"type": "string", "enum": ["agreement reached", "partial agreement", "no agreement"]},
        "outcome_summary": {"type": "string"},
        "criteria": {
            "type": "object",
            "properties": {
                name: {
                    "type": "object",
                    "properties": {
                        "score": {"type": "integer", "minimum": 0, "maximum": 25},
                        "justification": {"type": "string"},
                        "evidence": {"type": "string"},
                    },
                    "required": ["score", "justification", "evidence"],
                    "additionalProperties": False,
                }
                for name in CRITERIA
            },
            "required": list(CRITERIA),
            "additionalProperties": False,
        },
        "strengths": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"point": {"type": "string"}, "evidence": {"type": "string"}},
                "required": ["point", "evidence"],
                "additionalProperties": False,
            },
        },
        "weaknesses": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"point": {"type": "string"}, "evidence": {"type": "string"}},
                "required": ["point", "evidence"],
                "additionalProperties": False,
            },
        },
        "suggestions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "action": {"type": "string"},
                    "practice_example": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["action", "practice_example", "reason"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["outcome", "outcome_summary", "criteria", "strengths", "weaknesses", "suggestions"],
    "additionalProperties": False,
}

_QUOTE_TRANSLATION = str.maketrans({
    "‘": "'", "’": "'", "‛": "'",
    "“": '"', "”": '"', "„": '"',
    "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-",
})


def _normalized_evidence(text: str) -> str:
    """Normalize typography and whitespace while preserving the quoted wording."""
    normalized = unicodedata.normalize("NFKC", text).translate(_QUOTE_TRANSLATION).casefold()
    normalized = normalized.strip().strip("\"'").strip()
    return re.sub(r"\s+", " ", normalized)


def _contains_evidence(transcript: str, evidence: str) -> bool:
    quote = _normalized_evidence(evidence)
    return bool(quote) and quote in _normalized_evidence(transcript)


def evaluate_transcript(scenario: dict, personality_name: str, messages: list[dict], api_key: str) -> dict:
    """Evaluate the complete transcript and validate the model's JSON response."""
    rubric = "\n".join(f"- {name}: {description}" for name, description in CRITERIA.items())
    instructions = f"""You are an impartial negotiation skills evaluator. Evaluate the user's performance,
not the AI counterpart. Use only evidence in the full transcript. Never invent quotes or events.

Scenario: {scenario['title']}
User goal: {scenario['user_goal']}
AI personality: {personality_name}

Score each criterion from 0 to 25 and give a brief, transcript-specific justification.
Use these score bands: 21-25 consistently strong with clear evidence; 16-20 mostly
strong with minor gaps; 10-15 mixed or inconsistent; 5-9 weak with few positive
examples; 0-4 absent or counter-productive.
For each criterion, copy a short transcript excerpt exactly as evidence, preserving its words.
For every strength and weakness, also provide an exact quote from the transcript. If no direct evidence supports a
strength or weakness, omit that item. Never invent or paraphrase quoted evidence.
Rubric:
{rubric}

Return the required structured result. For each criterion, include an exact short quote from
the transcript in `evidence`; every strength and weakness must also include an exact transcript
quote. Never invent or paraphrase quoted evidence. The summary must state final terms actually
agreed, or say no terms were agreed. Every suggestion must give a concrete action, a short
example sentence the user could try, and why it would help."""

    response = create_response(
        api_key=api_key,
        instructions=instructions,
        input=[{"role": message["role"], "content": message["content"]} for message in messages],
        text={
            "format": {
                "type": "json_schema",
                "name": "negotiation_evaluation",
                "strict": True,
                "schema": EVALUATION_SCHEMA,
            }
        },
    )
    result = json.loads(response.output_text)
    if not isinstance(result, dict):
        raise ValueError("Evaluation response was not a JSON object.")

    allowed_outcomes = {"agreement reached", "partial agreement", "no agreement"}
    if result.get("outcome") not in allowed_outcomes:
        raise ValueError("Evaluation returned an unsupported outcome.")
    if not isinstance(result.get("outcome_summary"), str) or not result["outcome_summary"].strip():
        raise ValueError("Evaluation did not include an outcome summary.")
    transcript_text = "\n".join(message["content"] for message in messages)
    criteria = result.get("criteria")
    if not isinstance(criteria, dict) or set(criteria) != set(CRITERIA):
        raise ValueError("Evaluation did not include all rubric criteria.")
    for name, item in criteria.items():
        score = item.get("score") if isinstance(item, dict) else None
        justification = item.get("justification") if isinstance(item, dict) else None
        evidence = item.get("evidence") if isinstance(item, dict) else None
        if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 25:
            raise ValueError(f"Evaluation returned an invalid score for {name}.")
        if not isinstance(justification, str) or not justification.strip():
            raise ValueError(f"Evaluation did not justify the {name} score.")
        if not isinstance(evidence, str) or not evidence.strip() or not _contains_evidence(transcript_text, evidence):
            raise ValueError(f"Evaluation did not cite transcript evidence for {name}.")
    for field in ("strengths", "weaknesses"):
        items = result.get(field)
        if not isinstance(items, list):
            raise ValueError(f"Evaluation returned an invalid {field} list.")
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("point"), str) or not item["point"].strip():
                raise ValueError(f"Evaluation returned an invalid {field} item.")
            evidence = item.get("evidence")
            if not isinstance(evidence, str) or not evidence.strip() or not _contains_evidence(transcript_text, evidence):
                raise ValueError(f"Evaluation returned unsupported evidence for {field}.")
    suggestions = result.get("suggestions")
    if not isinstance(suggestions, list) or not all(
        isinstance(item, dict)
        and all(isinstance(item.get(field), str) and item[field].strip() for field in ("action", "practice_example", "reason"))
        for item in suggestions
    ):
        raise ValueError("Evaluation returned an invalid suggestions list.")

    result["total"] = sum(item["score"] for item in criteria.values())
    result["band"] = (
        "Excellent" if result["total"] >= 85 else
        "Good" if result["total"] >= 70 else
        "Average, needs practice" if result["total"] >= 50 else
        "Needs significant improvement"
    )
    return result
