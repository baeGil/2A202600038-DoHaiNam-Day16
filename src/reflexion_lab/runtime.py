import json
import time
import ollama
from openai import OpenAI
from .schemas import QAExample, JudgeResult, ReflectionEntry
from .prompts import (
    ACTOR_SYSTEM, ACTOR_USER_TEMPLATE,
    EVALUATOR_SYSTEM, EVALUATOR_USER_TEMPLATE,
    REFLECTOR_SYSTEM, REFLECTOR_USER_TEMPLATE
)
from .config import config

# Initialize OpenAI client if needed
openai_client = None
if config.RUNTIME_MODE == "openai":
    openai_client = OpenAI(api_key=config.OPENAI_API_KEY)

def call_ollama(system_prompt: str, user_prompt: str, format: str = "") -> dict:
    start_time = time.perf_counter()
    response = ollama.chat(
        model=config.MODEL_NAME,
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt},
        ],
        format=format
    )
    end_time = time.perf_counter()
    
    latency_ms = (end_time - start_time) * 1000
    prompt_tokens = response.get('prompt_eval_count', 0)
    completion_tokens = response.get('eval_count', 0)
    total_tokens = prompt_tokens + completion_tokens
    
    return {
        "content": response['message']['content'],
        "tokens": total_tokens,
        "latency_ms": latency_ms
    }

def call_openai(system_prompt: str, user_prompt: str, response_format: str = "text") -> dict:
    if not openai_client:
        return {"content": "Error: OpenAI client not initialized", "tokens": 0, "latency_ms": 0}
    
    start_time = time.perf_counter()
    
    extra_args = {}
    if response_format == "json":
        extra_args["response_format"] = {"type": "json_object"}

    response = openai_client.chat.completions.create(
        model=config.MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        **extra_args
    )
    end_time = time.perf_counter()
    
    latency_ms = (end_time - start_time) * 1000
    total_tokens = response.usage.total_tokens
    
    return {
        "content": response.choices[0].message.content,
        "tokens": total_tokens,
        "latency_ms": latency_ms
    }

def generic_call(system_prompt: str, user_prompt: str, format: str = "") -> dict:
    if config.RUNTIME_MODE == "ollama":
        return call_ollama(system_prompt, user_prompt, format)
    elif config.RUNTIME_MODE == "openai":
        json_format = "json" if format == "json" else "text"
        return call_openai(system_prompt, user_prompt, json_format)
    else:
        raise ValueError(f"Unknown runtime mode: {config.RUNTIME_MODE}")

def actor_answer(example: QAExample, attempt_id: int, agent_type: str, reflection_memory: list[str]) -> dict:
    context_str = "\n".join([f"[{c.title}]: {c.text}" for c in example.context])
    
    reflection_history = ""
    if reflection_memory:
        reflection_history = "Previous Lessons:\n" + "\n".join([f"- {r}" for r in reflection_memory])
    
    user_prompt = ACTOR_USER_TEMPLATE.format(
        context=context_str,
        question=example.question,
        reflection_history=reflection_history
    )
    
    return generic_call(ACTOR_SYSTEM, user_prompt)

def evaluator(example: QAExample, answer: str) -> dict:
    user_prompt = EVALUATOR_USER_TEMPLATE.format(
        question=example.question,
        gold_answer=example.gold_answer,
        answer=answer
    )
    
    res = generic_call(EVALUATOR_SYSTEM, user_prompt, format="json")
    try:
        data = json.loads(res["content"])
        res["judge"] = JudgeResult(
            score=data.get("score", 0),
            reason=data.get("reason", "No reason provided"),
            missing_evidence=data.get("missing_evidence", []),
            spurious_claims=data.get("spurious_claims", [])
        )
    except Exception as e:
        res["judge"] = JudgeResult(score=0, reason=f"Failed to parse evaluator response: {str(e)}")
    
    return res

def reflector(example: QAExample, attempt_id: int, judge: JudgeResult, answer: str) -> dict:
    context_str = "\n".join([f"[{c.title}]: {c.text}" for c in example.context])
    user_prompt = REFLECTOR_USER_TEMPLATE.format(
        question=example.question,
        context=context_str,
        answer=answer,
        reason=judge.reason,
        missing_evidence=", ".join(judge.missing_evidence),
        spurious_claims=", ".join(judge.spurious_claims)
    )
    
    res = generic_call(REFLECTOR_SYSTEM, user_prompt, format="json")
    try:
        data = json.loads(res["content"])
        res["reflection"] = ReflectionEntry(
            attempt_id=attempt_id,
            failure_reason=data.get("failure_reason", "Unknown"),
            lesson=data.get("lesson", "No specific lesson"),
            next_strategy=data.get("next_strategy", "Try again")
        )
    except Exception as e:
        res["reflection"] = ReflectionEntry(
            attempt_id=attempt_id,
            failure_reason=f"Failed to parse reflector response: {str(e)}",
            lesson="None",
            next_strategy="Retry logic"
        )
    
    return res
