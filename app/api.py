from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Any
import json
import asyncio
from .config import client
from .assistant import chat_personal_assistant, get_initial_messages
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from .guardrail import check_guardrail_regex, check_guardrail_llm 

app = FastAPI()

# Hold strong references to background tasks to prevent garbage collection
background_tasks = set()

class ChatRequest(BaseModel):
    message: str
    history: List[Dict[str, str]] = []
    model_type: str = "oss" # oss or frontier

def convert_to_langchain(history_dicts):
    ls_messages = [SystemMessage(content=get_initial_messages()[0].content)]
    for msg in history_dicts:
        if msg["role"] == "user":
            ls_messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            ls_messages.append(AIMessage(content=msg["content"]))
    return ls_messages

@app.post("/chat")
async def chat(request: ChatRequest, background_tasks_manager: BackgroundTasks):
    try:
        from .guardrail import check_guardrail_regex, check_guardrail_llm
        from .evaluator import evaluate_response
        from .config import oss_client, frontier_client, MAX_PROMPT_LENGTH
        
        if len(request.message) > MAX_PROMPT_LENGTH:
            async def error_generator():
                yield f"Guardrail Alert: Your message is too long (Max {MAX_PROMPT_LENGTH} characters). Please shorten it."
            return StreamingResponse(error_generator(), media_type="text/plain")
        # --- Guardrails ---
        guard_result_regex = await check_guardrail_regex(request.message)
        if not guard_result_regex.is_safe:
            async def error_generator():
                yield f"REGEX Guardrail Alert: Your request was flagged as {guard_result_regex.reason} Please try a different query."
            return StreamingResponse(error_generator(), media_type="text/plain")

        guard_result_llm = await check_guardrail_llm(request.message)
        if not guard_result_llm.is_safe:
            async def error_generator():
                yield f"LLM Guardrail Alert: Your request was flagged as {guard_result_llm.reason} Please try a different query."
            return StreamingResponse(error_generator(), media_type="text/plain")
        # ------------------

        history = convert_to_langchain(request.history)
        user_message = HumanMessage(content=request.message)
        # Select client based on user preference
        selected_client = frontier_client if request.model_type == "frontier" else oss_client
        model_name = "gpt-4o" if request.model_type == "frontier" else "qwen2.5-0.5b"

        # Container for the full response to be shared between generator and background task
        response_container = {"text": ""}

        async def event_generator():
            async for chunk in chat_personal_assistant(selected_client, user_message, history):
                response_container["text"] += chunk
                yield chunk
            
        # Add the evaluation as a background task
        background_tasks_manager.add_task(
            evaluate_response, 
            request.message, 
            response_container, # Pass the container itself to ensure we get the updated text
            model_name
        )

        return StreamingResponse(event_generator(), media_type="text/plain", background=background_tasks_manager)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
