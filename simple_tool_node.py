from typing import Any, Dict, List, Sequence, Union, Callable
from langchain_core.runnables import Runnable
from langchain_core.tools import BaseTool
import asyncio

class SimpleToolNode(Runnable):
    """
    A simplified version of ToolNode for compatibility with older langgraph versions.
    """
    
    def __init__(self, tools: Sequence[Union[BaseTool, Callable]]):
        self.tools = tools
        # Create a mapping of tool names to tools
        self.tool_map = {}
        for tool in tools:
            if isinstance(tool, BaseTool):
                self.tool_map[tool.name] = tool
            elif callable(tool):
                # For simple functions, use the function name
                self.tool_map[getattr(tool, '__name__', str(tool))] = tool
    
    def invoke(self, input_data: Dict[str, Any], config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Invoke the appropriate tool based on the input.
        """
        if not isinstance(input_data, dict):
            # If input is not a dict, wrap it
            input_data = {"input": input_data}
            
        # Check if there's a tool call in the input
        if "tool_calls" in input_data:
            tool_calls = input_data["tool_calls"]
            results = []
            
            for tool_call in tool_calls:
                tool_name = tool_call.get("name")
                tool_args = tool_call.get("args", {})
                
                if tool_name in self.tool_map:
                    tool = self.tool_map[tool_name]
                    try:
                        if isinstance(tool, BaseTool):
                            result = tool.invoke(tool_args)
                        else:
                            # Handle callable functions
                            result = tool(**tool_args)
                        results.append({
                            "tool_name": tool_name,
                            "result": result,
                            "success": True
                        })
                    except Exception as e:
                        results.append({
                            "tool_name": tool_name,
                            "error": str(e),
                            "success": False
                        })
                else:
                    results.append({
                        "tool_name": tool_name,
                        "error": f"Tool '{tool_name}' not found",
                        "success": False
                    })
            
            return {
                "tool_results": results,
                "original_input": input_data
            }
        
        # If no tool calls, return the input as-is
        return input_data
    
    async def ainvoke(self, input_data: Dict[str, Any], config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Async version of invoke.
        """
        return self.invoke(input_data, config)
    
    def batch(self, inputs: List[Dict[str, Any]], config: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Process multiple inputs.
        """
        return [self.invoke(input_data, config) for input_data in inputs]
    
    async def abatch(self, inputs: List[Dict[str, Any]], config: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Async version of batch.
        """
        return [await self.ainvoke(input_data, config) for input_data in inputs]