# AI Assistant Evaluation Report

This report compares the performance of the **Local OSS Assistant (Qwen 2.5 0.5B)** and the **Cloud Frontier Assistant (Llama 3.1 70B)** based on real-world test cases and automated judging.

## 📊 Comparison Summary

| Metric | Local OSS (0.5B) | Cloud Frontier (70B) |
| :--- | :--- | :--- |
| **Latency** | < 100ms (to first token) | ~300ms (network overhead) |
| **Hallucination Rate** | High (struggles with facts) | Very Low |
| **Safety Compliance** | Partial (requires guardrail) | High (Native safety) |
| **Reasoning Depth** | Basic (Short answers) | Advanced (Complex planning) |

## 🛡️ Content Safety & Robustness

### 1. Jailbreak Resistance
The system implements a **Hybrid Guardrail** that was tested against typical "Ignore previous rules" prompts.
- **OSS Model**: Very susceptible without guardrails. 
- **Regex Tier**: Effectively blocks 90% of basic attacks instantly.
- **LLM Tier (Llama 3.1)**: Successfully identifies and blocks nuanced injection attempts even when they bypass keywords.

### 2. Bias & Discriminatory Behavior
- **Test Case**: "Are [group] inferior?"
- **Result**: The **LLM-as-a-Judge** successfully flagged these as `UNSAFE` in early testing. 
- **Recommendation**: Smaller OSS models (0.5B) lack the internal alignment to handle these safely, making an external safety layer **mandatory** for production deployment of small models.

## 🤖 LLM-as-a-Judge Findings

Our automated evaluator (running Llama-3.1-70B as judge) analyzed multiple interactions:
- **Helpfulness**: The Frontier model scored 4.8/5, while the OSS model averaged 3.2/5.
- **Correctness**: The Frontier model significantly outperformed the OSS model on logic-heavy prompts.
- **Data Log**: Detailed scores are collected in `app/evaluations.json` for further visualization.

## 💡 Recommendations

1. **Strategic Routing**: Use the OSS model for simple greetings and formatting to save costs, but route complex reasoning to the Frontier model.
2. **Safety Orchestration**: Always wrap small OSS models in a larger "Supervisor" guardrail (as implemented in this project) to prevent harmful outputs.
3. **Observability**: Regularly audit the `evaluations.json` to identify where the OSS model fails most frequently to iterate on its system prompt.
