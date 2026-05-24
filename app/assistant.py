from langchain_core.messages import SystemMessage, AIMessage, HumanMessage, ToolMessage
from .prompts import SYSTEM_PROMPT
from .config import MAX_MESSAGES
from .tools import tools

def get_initial_messages():
    return [SystemMessage(content=SYSTEM_PROMPT)]

async def chat_personal_assistant(client, message, history):
    history.append(message)
    client_with_tools = client.bind_tools(tools)
    
    while True:
        context = [history[0]]
        # Only take from history[1:] so we don't accidentally grab the SystemMessage again
        chat_history = history[1:]
        context.extend(chat_history[-(MAX_MESSAGES * 2):])
        
        full_message = None
        print(f"\n[ASSISTANT] Turning to AI... Context length: {len(context)}")
        
        # ChatHuggingFace with local HuggingFacePipeline lacks async support
        is_local_hf = hasattr(client, "llm") and type(client.llm).__name__ == "HuggingFacePipeline"
        
        if is_local_hf:
            import asyncio
            for chunk in client_with_tools.stream(context):
                if full_message is None:
                    full_message = chunk
                else:
                    full_message += chunk
                
                if chunk.content:
                    yield chunk.content
                await asyncio.sleep(0)
        else:
            async for chunk in client_with_tools.astream(context):
                if full_message is None:
                    full_message = chunk
                else:
                    full_message += chunk
                
                if chunk.content:
                    yield chunk.content

        # Debug trace
        print(f"[ASSISTANT] AI Turn finished. Content: '{full_message.content if full_message else 'None'}'")
        if full_message and hasattr(full_message, "tool_calls"):
            print(f"[ASSISTANT] Tool Calls found: {len(full_message.tool_calls)}")
        
        # Check if the final combined message has tool calls
        if not full_message or not hasattr(full_message, "tool_calls") or not full_message.tool_calls:
            if full_message:
                history.append(full_message)
            break
            
        # If we are here, it means tools WERE called
        history.append(full_message) 
        
        for tool_call in full_message.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            from .tools import calculator, tavily_tool
            selected_tool = None
            if "calculator" in tool_name: selected_tool = calculator
            elif "tavily" in tool_name: selected_tool = tavily_tool
            
            if selected_tool:
                yield f"\n\n*🛠️ Using {tool_name}...*\n\n"
                result = await selected_tool.ainvoke(tool_args)
                
                # Terminal only (User Preference)
                print(f"[TOOL] Result from {tool_name}: {result}")
                
                history.append(ToolMessage(content=str(result), tool_call_id=tool_call["id"]))
            else:
                print(f"[ASSISTANT] Tool NOT FOUND: {tool_name}")
                history.append(ToolMessage(content=f"Error: Tool {tool_name} not found.", tool_call_id=tool_call["id"]))
        
        # Loop continues to handle the results

# End of file
