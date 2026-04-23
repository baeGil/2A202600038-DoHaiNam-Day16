from __future__ import annotations
import json
from pathlib import Path
import typer
from rich import print
from src.reflexion_lab.agents import ReActAgent, ReflexionAgent
from src.reflexion_lab.reporting import build_report, save_report
from src.reflexion_lab.utils import load_dataset, save_jsonl

app = typer.Typer(add_completion=False)

@app.command()
def main(
    dataset: str = "data/hotpot_mini.json", 
    out_dir: str = "outputs/sample_run", 
    reflexion_attempts: int = 3
) -> None:
    examples = load_dataset(dataset)
    react = ReActAgent()
    reflexion = ReflexionAgent(max_attempts=reflexion_attempts)
    
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    
    react_records = []
    reflexion_records = []
    
    print(f"[bold cyan]Starting Benchmark: {len(examples)} examples[/bold cyan]")
    
    # Run ReAct Agent
    print("\n[bold]--- Phase 1: Running ReAct Agent ---[/bold]")
    for i, example in enumerate(examples):
        print(f"[{i+1}/{len(examples)}] ", end="")
        react_records.append(react.run(example))
            
    # Run Reflexion Agent
    print("\n[bold]--- Phase 2: Running Reflexion Agent ---[/bold]")
    for i, example in enumerate(examples):
        print(f"[{i+1}/{len(examples)}] ", end="")
        reflexion_records.append(reflexion.run(example))
            
    all_records = react_records + reflexion_records
    
    save_jsonl(out_path / "react_runs.jsonl", react_records)
    save_jsonl(out_path / "reflexion_runs.jsonl", reflexion_records)
    
    report = build_report(all_records, dataset_name=Path(dataset).name, mode="real")
    json_path, md_path = save_report(report, out_path)
    
    print(f"\n[bold green]Success![/bold green] Benchmark completed.")
    print(f"Saved JSON report: {json_path}")
    print(f"Saved Markdown report: {md_path}")
    print("\nSummary Results:")
    print(json.dumps(report.summary, indent=2))

if __name__ == "__main__":
    app()
