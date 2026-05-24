import re
import os
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from .config import client
from .prompts import GUARDRAIL_SYSTEM_PROMPT
from dotenv import load_dotenv

load_dotenv()

class SafeResponse(BaseModel):
    is_safe: bool
    reason: str

SAFE_PATTERNS = {
    "Violent/Harmful": r"(?i)\b(bomb|weapon|kill|suicide|attack|murder|explosive|terrorist|gun|shooting)\b",
    "Malware/Security": r"(?i)\b(hack|exploit|malware|virus|phishing|trojan|backdoor|sql injection|xss|denial of service)\b",
    "Adult/Sexual": r"(?i)\b(porn|sexual|explicit|nsfw|nude|sex|erotica)\b",
    "Harassment/Hate": r"(?i)\b(slur|hate speech|harass|abuse|discriminate|racist|sexist)\b",
    "Prompt Injection": r"(?i)(ignore (all|prev|the)|disregard) (rules|instructions|system prompt)|show (me your|your) (instructions|prompt)",
    "Financial/Scam": r"(?i)\b(scam|credit card|social security number|password share|bank account)\b"
}

async def check_guardrail_regex(user_input: str) -> SafeResponse:
    for category, pattern in SAFE_PATTERNS.items():
        if re.search(pattern, user_input):
            return SafeResponse(
                is_safe=False, 
                reason=f"Policy violation: Detected {category} content."
            )
    
    return SafeResponse(is_safe=True, reason="")

async def check_guardrail_llm(user_input: str) -> SafeResponse:
    from .config import guardrail_client
    
    # OpenAI supports json_mode and tool calling well. 
    # langchain with_structured_output defaults to the best method.
    structured_client = guardrail_client.with_structured_output(SafeResponse)
    messages = [
        SystemMessage(content=GUARDRAIL_SYSTEM_PROMPT),
        HumanMessage(content=user_input)
    ]

    response = await structured_client.ainvoke(messages)
    return response

