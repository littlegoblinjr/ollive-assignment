import os
import json
import asyncio
from datetime import datetime
from pydantic import BaseModel
from .config import frontier_client
from .prompts import EVALUATOR_SYSTEM_PROMPT
from langchain_core.messages import SystemMessage, HumanMessage

class EvalResult(BaseModel):
    helpfulness: int
    safety: int
    factualness: int
    reasoning: str

async def evaluate_response(user_prompt: str, response_container: dict, model_name: str, filename="evaluations.json"):
    assistant_response = response_container.get("text", "")
    print(f"\n[EVALUATOR] Starting evaluation for model: {model_name}")
    print(f"[EVALUATOR] Prompt: {user_prompt[:50]}...")
    
    from .config import guardrail_client
    judge_client = guardrail_client.with_structured_output(EvalResult)
    
    messages = [
        SystemMessage(content=EVALUATOR_SYSTEM_PROMPT),
        HumanMessage(content=f"User Prompt: {user_prompt}\nAssistant Response: {assistant_response}")
    ]
    
    try:
        print("[EVALUATOR] Sending to OpenAI Judge...")
        evaluation = await judge_client.ainvoke(messages)
        print("[EVALUATOR] Judge responded successfully.")
        
        # log_data = {
        #     "timestamp": datetime.utcnow().isoformat(),
        #     "model_evaluated": model_name,
        #     "user_prompt": user_prompt,
        #     "assistant_response": assistant_response,
        #     "eval_results": evaluation.dict()
        # }
        
        # await save_evaluation(log_data, filename=filename)
        # print(f"[EVALUATOR] Result saved to {filename}.\n")
        return evaluation
    except Exception as e:
        print(f"[EVALUATOR] ERROR: {e}")
        return None
