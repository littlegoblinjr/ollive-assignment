import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# OSS Model Client (HuggingFace Transformers — no Ollama needed)
from langchain_huggingface import ChatHuggingFace, HuggingFacePipeline
from transformers import pipeline as hf_pipeline

_pipe = hf_pipeline(
    "text-generation",
    model="./model-cache/Qwen2.5" if os.name == 'nt' else "Qwen/Qwen2.5-0.5B-Instruct",
    max_new_tokens=512,
    temperature=0.5,
    do_sample=True,
    device="cpu",
    trust_remote_code=True,
)
oss_client = ChatHuggingFace(llm=HuggingFacePipeline(pipeline=_pipe))


# Frontier Model Client (OpenAI GPT-4o)
frontier_client = ChatOpenAI(
    model="gpt-4o",
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0.5
)

from langchain_groq import ChatGroq

# Dedicated Guardrail/Evaluator Client (High speed, reliable reasoning)
guardrail_client = ChatGroq(
    model="llama-3.3-70b-versatile", 
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.5
)

# Default used for chat
client = oss_client

MAX_MESSAGES = 3
MAX_PROMPT_LENGTH = 1000
