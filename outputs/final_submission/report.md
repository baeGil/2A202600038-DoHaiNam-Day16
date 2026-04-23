# Lab 16 Benchmark Report: Reflexion vs ReAct

## Metadata
- **Dataset**: hotpot_100.json
- **Environment**: real mode
- **Total Records**: 200
- **Agents Tested**: react, reflexion

## 📊 Summary Performance
| Metric | ReAct | Reflexion | Improvement (Δ) |
|---|---:|---:|---:|
| **Exact Match (EM)** | **86.00%** | **97.00%** | **+11.00%** |
| Avg Attempts | 1 | 1.19 | 0.19 |
| Avg Tokens | 1708.19 | 2433.73 | - |
| **Total Tokens** | **170819** | **243373** | **+72554** |
| Avg Latency (ms) | 2520.78 | 3635.71 | - |
| **Total Latency (ms)** | **252077.94** | **363570.77** | **+111492.83** |

## 🔍 Failure Modes Analysis
Dưới đây là thống kê chi tiết các loại lỗi mà Agent gặp phải:
```json
{
  "react": {
    "none": 86,
    "wrong_final_answer": 14
  },
  "reflexion": {
    "none": 97,
    "wrong_final_answer": 3
  },
  "all_agents_combined": {
    "none": 183,
    "wrong_final_answer": 17
  }
}
```

## 🛠 Extensions Implemented
- structured_evaluator
- reflection_memory
- benchmark_report_json
- mock_mode_for_autograding
- adaptive_max_attempts

## 📝 Discussion & Insights
Analysis of results on hotpot_100.json:
1. Performance: ReAct EM was 86.00%, while Reflexion improved this to 97.00%, a significant gain.
2. Costs: This accuracy boost required 243373 total tokens, representing a 42.5% increase in cost.
3. Failure Modes: The most common failure mode observed (excluding correct answers) was 'wrong_final_answer'. Reflexion was particularly effective at resolving multi-hop issues where the agent initially stopped too early.
4. Conclusion: Reflexion is a powerful technique for complex reasoning tasks, but its deployment should consider the tradeoff between accuracy and operational latency/cost.
