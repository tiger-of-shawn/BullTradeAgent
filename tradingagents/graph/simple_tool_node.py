"""Simple ToolNode implementation for older langgraph versions."""

from typing import List, Dict, Any, Callable
from langchain_core.tools import Tool
from langchain_core.runnables import Runnable


class SimpleToolNode(Runnable):
    """A simple ToolNode implementation that wraps a list of tools."""
    
    def __init__(self, tools: List[Callable]):
        self.tools = []
        for tool in tools:
            # Handle different types of tool objects
            if hasattr(tool, 'name') and hasattr(tool, 'func'):
                # This is already a Tool object
                tool_obj = tool
            elif hasattr(tool, '__name__'):
                # This is a function
                tool_obj = Tool(
                    name=tool.__name__,
                    description=getattr(tool, '__doc__', '') or f"Tool for {tool.__name__}",
                    func=tool
                )
            else:
                # Fallback: use the tool's name attribute or string representation
                tool_name = getattr(tool, 'name', str(tool))
                tool_obj = Tool(
                    name=tool_name,
                    description=getattr(tool, 'description', f"Tool for {tool_name}"),
                    func=getattr(tool, 'func', tool)
                )
            self.tools.append(tool_obj)
    
    def invoke(self, input_data: Dict[str, Any], config: Dict[str, Any] = None) -> Dict[str, Any]:
        """Invoke the tool node with input data."""
        # Extract messages from input
        messages = input_data.get("messages", [])
        if not messages:
            return {"messages": []}
        
        # Get the last message
        last_message = messages[-1]
        
        # Check if the message has tool calls
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            tool_calls = last_message.tool_calls
            tool_responses = []
            
            for tool_call in tool_calls:
                tool_name = tool_call.get("name")
                tool_args = tool_call.get("args", {})
                
                # Find the matching tool
                matching_tool = None
                for tool in self.tools:
                    if tool.name == tool_name:
                        matching_tool = tool
                        break
                
                if matching_tool:
                    try:
                        # Execute the tool
                        result = matching_tool.func(**tool_args)
                        tool_responses.append({
                            "tool_call_id": tool_call.get("id"),
                            "output": result
                        })
                    except Exception as e:
                        tool_responses.append({
                            "tool_call_id": tool_call.get("id"),
                            "output": f"Error: {str(e)}"
                        })
            
            return {"messages": tool_responses}
        
        return {"messages": []}
    
    def stream(self, input_data: Dict[str, Any], config: Dict[str, Any] = None):
        """Stream the tool node output."""
        result = self.invoke(input_data, config)
        yield result