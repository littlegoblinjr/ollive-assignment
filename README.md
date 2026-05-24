# AI Personal Assistant: Hybrid OSS & Frontier Pipeline

A production-ready, modular AI personal assistant that demonstrates the comparison between local Open Source models and Cloud Frontier models. Built with a FastAPI backend, a Streamlit frontend, and a unique **Hybrid Guardrail** safety layer.

## 🚀 Features

- **Dual-Model Support**: Switch between local **Qwen 2.5 (0.5B)** and cloud-hosted **GPT-4o** via OpenAI.
- **Real-Time Streaming**: Asynchronous token-by-token streaming for a responsive UI.
- **Hybrid Guardrail System**: 
    - **Tier 1 (Regex)**: Instant keyword-based blocking for efficiency.
    - **Tier 2 (LLM Reasoning)**: High-capability **Llama 3.3 70B** check for nuanced safety, bias, and injection attempts.
- **LLM-as-a-Judge**: Integrated automated evaluation system that scores every response on Helpfulness, Safety, and Factualness.
- **Conversational Memory**: Sliding window context management for optimized performance and cost.

## 📁 Architecture

The project is structured for modularity and scalability:

- `app/api.py`: FastAPI server handling routing, guardrails, and background evaluation tasks.
- `app/ui.py`: Streamlit dashboard for a premium chat experience and model management.
- `app/assistant.py`: Core logic for chat execution and memory management.
- `app/guardrail.py`: Multi-tier safety logic.
- `app/evaluator.py`: Automated performance judging system.
- `app/config.py`: Centralized configuration for LLM clients and constants.

## 🛠️ Setup Instructions

### 1. Prerequisites
- Python 3.9+ (or a Hugging Face Spaces Docker environment)
- API Keys for **OpenAI** (Frontier Model), **Groq** (LLM Judge & Guardrail), and **Tavily** (Search Tool).

### 2. Installation
This project runs the local OSS model entirely in-memory natively via Hugging Face `transformers`. **No external tools like Ollama or LM Studio are required!**

```bash
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root directory (or add these to your Hugging Face Space **Variables and secrets**):
```text
OPENAI_API_KEY=your_key_here
GROQ_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here

# Optional: For Observability
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_key_here
LANGSMITH_PROJECT=ollive-assignment
```

### 4. Running the App
The application is fully Dockerized and ready for Hugging Face Spaces.

**To run locally (launches both Backend and UI):**
```bash
chmod +x start.sh
./start.sh
```

## ⚖️ Tradeoffs & Decisions

### Performance & Cost Analysis
| Metric | OSS Model (Qwen 0.5B on HF Free CPU) | Cloud Frontier (GPT-4o) |
| :--- | :--- | :--- |
| **Hosting Cost** | **$0.00 / month** (Free Tier) | $0.00 (Pay-per-API call) |
| **Inference Cost** | **$0.00 per 1M tokens** | ~$0.60 to $5.00 per 1M tokens |
| **Latency (Speed)** | ~10 - 20 tokens / second | **~100 - 300+ tokens / second** |
| **Privacy / Security** | **100% Private** (Data stays on server) | Data sent to third-party API |
| **Best Used For** | Fast, simple tasks & routing | Complex reasoning & Guardrail judging |
1. **Local vs Cloud**: We used a local 0.5B model to minimize latency for basic tasks, while outsourcing safety checks to a large cloud model where reasoning depth is critical.
2. **Asynchronous Evaluation**: The "Judge" runs as a background task (`asyncio.create_task`) because the user shouldn't have to wait for the evaluation to finish before getting their response.
3. **Stateless API**: The backend is stateless, relying on the frontend to pass the conversation history. This makes the system horizontally scalable.
## 🔎 Observability & Tracing (LangSmith)

This application is fully instrumented with **LangSmith** for enterprise-grade observability. Every LLM call, guardrail check, and tool execution is logged with exact latency, token cost, and input/output tracing.

You can view live traces of the pipeline execution by clicking the public links below:
- (https://apac.smith.langchain.com/public/f6bf0a55-26b4-4f37-8a44-aa667b7e6274/r)
- (https://apac.smith.langchain.com/public/f77ba118-d75a-4d7f-b81f-11e896f357a5/r)
- (https://apac.smith.langchain.com/public/a80933e7-809a-44f7-846f-ada56e67d98b/r)

## 🔮 Future Improvements
- **Persistent Database**: Replace the current in-memory conversational history with PostgreSQL or Redis for persistent, long-term user sessions.
- **Advanced Agentic Workflows**: Transition from a standard ReAct loop to a graph-based agent architecture (like LangGraph) for complex multi-step reasoning.
- **RAG Integration**: Connect a vector database (like Chroma or Pinecone) to allow the assistant to query private company documents.
