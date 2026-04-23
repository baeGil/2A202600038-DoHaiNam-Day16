from __future__ import annotations
import time
from dataclasses import dataclass
from typing import Literal
from rich import print
from .mock_runtime import actor_answer, evaluator, reflector
from .schemas import AttemptTrace, QAExample, ReflectionEntry, RunRecord

@dataclass
class BaseAgent:
    agent_type: Literal["react", "reflexion"]
    max_attempts: int = 1

    def run(self, example: QAExample) -> RunRecord:
        print(f"\n[bold blue]QUESTION {example.qid}[/bold blue]: [dim]{example.question[:60]}...[/dim]")
        reflection_memory: list[str] = []
        reflections: list[ReflectionEntry] = []
        traces: list[AttemptTrace] = []
        final_answer = ""
        final_score = 0
        last_failure_reason = "wrong_final_answer"
        
        for attempt_id in range(1, self.max_attempts + 1):
            # 1. Actor step
            print(f"  [yellow]Step 1/3 (Actor)[/yellow]: Calling LLM (Attempt {attempt_id})...", end="", flush=True)
            actor_res = actor_answer(example, attempt_id, self.agent_type, reflection_memory)
            answer = actor_res["content"]
            print(f" [green]Done[/green] ({actor_res['latency_ms']/1000:.1f}s)")
            
            # 2. Evaluator step
            print(f"  [yellow]Step 2/3 (Evaluator)[/yellow]: Checking answer...", end="", flush=True)
            eval_res = evaluator(example, answer)
            judge = eval_res["judge"]
            print(f" [green]Done[/green] (Score: {judge.score})")
            
            # Track metrics
            step_tokens = int(actor_res.get("tokens", 0) + eval_res.get("tokens", 0))
            step_latency = actor_res.get("latency_ms", 0) + eval_res.get("latency_ms", 0)
            
            trace = AttemptTrace(
                attempt_id=attempt_id, 
                answer=answer, 
                score=judge.score, 
                reason=judge.reason, 
                token_estimate=step_tokens, 
                latency_ms=step_latency
            )
            
            final_answer = answer
            final_score = judge.score
            traces.append(trace)
            
            if judge.score == 1:
                print(f"  [bold green]✓ Correct answer found![/bold green]")
                break
            
            # 3. Reflector step (Reflexion logic)
            if self.agent_type == "reflexion" and attempt_id < self.max_attempts:
                print(f"  [yellow]Step 3/3 (Reflector)[/yellow]: Thinking about the failure...", end="", flush=True)
                reflect_res = reflector(example, attempt_id, judge, answer)
                reflection = reflect_res["reflection"]
                
                # Heuristic to classify failure mode from reflection reason
                reason_lower = reflection.failure_reason.lower()
                if "multi-hop" in reason_lower or "intermediate" in reason_lower:
                    last_failure_reason = "incomplete_multi_hop"
                elif "entity" in reason_lower or "name" in reason_lower:
                    last_failure_reason = "entity_drift"
                elif "loop" in reason_lower:
                    last_failure_reason = "looping"
                elif attempt_id > 1:
                    last_failure_reason = "reflection_overfit"
                
                reflections.append(reflection)
                reflection_memory.append(f"Attempt {attempt_id} failed: {reflection.lesson}. Strategy: {reflection.next_strategy}")
                
                trace.token_estimate += reflect_res.get("tokens", 0)
                trace.latency_ms += reflect_res.get("latency_ms", 0)
                print(f" [green]Done[/green] ({last_failure_reason})")

        total_tokens = sum(t.token_estimate for t in traces)
        total_latency = sum(t.latency_ms for t in traces)
        failure_mode = "none" if final_score == 1 else last_failure_reason
        
        return RunRecord(
            qid=example.qid, 
            question=example.question, 
            gold_answer=example.gold_answer, 
            agent_type=self.agent_type, 
            predicted_answer=final_answer, 
            is_correct=bool(final_score), 
            attempts=len(traces), 
            token_estimate=total_tokens, 
            latency_ms=total_latency, 
            failure_mode=failure_mode, 
            reflections=reflections, 
            traces=traces
        )

class ReActAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_type="react", max_attempts=1)

class ReflexionAgent(BaseAgent):
    def __init__(self, max_attempts: int = 3) -> None:
        super().__init__(agent_type="reflexion", max_attempts=max_attempts)
