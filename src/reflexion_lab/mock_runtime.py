from __future__ import annotations
from .schemas import QAExample, JudgeResult, ReflectionEntry
from .utils import normalize_answer
from .config import config
from . import runtime

# --- Mock Implementations ---
FIRST_ATTEMPT_WRONG = {"hp2": "London", "hp4": "Atlantic Ocean", "hp6": "Red Sea", "hp8": "Andes"}

def mock_actor_answer(example: QAExample, attempt_id: int, agent_type: str, reflection_memory: list[str]) -> dict:
    if example.qid not in FIRST_ATTEMPT_WRONG:
        ans = example.gold_answer
    elif agent_type == "react":
        ans = FIRST_ATTEMPT_WRONG[example.qid]
    elif attempt_id == 1 and not reflection_memory:
        ans = FIRST_ATTEMPT_WRONG[example.qid]
    else:
        ans = example.gold_answer
    return {"content": ans, "tokens": 100, "latency_ms": 50}

def mock_evaluator(example: QAExample, answer: str) -> dict:
    if normalize_answer(example.gold_answer) == normalize_answer(answer):
        judge = JudgeResult(score=1, reason="Correct.")
    else:
        judge = JudgeResult(score=0, reason="Incorrect.")
    return {"judge": judge, "tokens": 50, "latency_ms": 20}

def mock_reflector(example: QAExample, attempt_id: int, judge: JudgeResult, answer: str) -> dict:
    reflection = ReflectionEntry(attempt_id=attempt_id, failure_reason=judge.reason, lesson="Try harder", next_strategy="Look at context")
    return {"reflection": reflection, "tokens": 80, "latency_ms": 30}

# --- Dispatcher ---

def actor_answer(example: QAExample, attempt_id: int, agent_type: str, reflection_memory: list[str]) -> dict:
    if config.RUNTIME_MODE == "mock":
        return mock_actor_answer(example, attempt_id, agent_type, reflection_memory)
    return runtime.actor_answer(example, attempt_id, agent_type, reflection_memory)

def evaluator(example: QAExample, answer: str) -> dict:
    if config.RUNTIME_MODE == "mock":
        return mock_evaluator(example, answer)
    return runtime.evaluator(example, answer)

def reflector(example: QAExample, attempt_id: int, judge: JudgeResult, answer: str) -> dict:
    if config.RUNTIME_MODE == "mock":
        return mock_reflector(example, attempt_id, judge, answer)
    return runtime.reflector(example, attempt_id, judge, answer)
