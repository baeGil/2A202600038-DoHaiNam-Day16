# Lab 16 Benchmark Report

## Metadata
- Dataset: hotpot_mini.json
- Mode: real
- Records: 16
- Agents: react, reflexion

## Summary
| Metric | ReAct | Reflexion | Delta |
|---|---:|---:|---:|
| EM (Accuracy) | 1.0 | 1.0 | 0.0 |
| Avg attempts | 1 | 1 | 0 |
| Avg tokens | 340.12 | 338 | - |
| **Total Tokens** | **2721** | **2704** | **-17** |
| Avg latency (ms) | 2403.35 | 2096.97 | - |
| **Total Latency (ms)** | **19226.76** | **16775.72** | **-2451.04** |

## Failure modes
```json
{
  "react": {
    "none": 8
  },
  "reflexion": {
    "none": 8
  }
}
```

## Extensions implemented
- structured_evaluator
- reflection_memory
- benchmark_report_json
- mock_mode_for_autograding

## Discussion
In this run on hotpot_mini.json, ReAct achieved an EM of 1.0 while Reflexion achieved 1.0. Reflexion consumed a total of 2704 tokens compared to 2721 for ReAct. Reflexion provides self-correction capabilities at the cost of additional compute and time. Future improvements could include better memory management and more precise evaluation criteria.
