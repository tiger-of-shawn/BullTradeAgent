import os
from typing import Any, Dict, List, Optional
from langchain_core.language_models import BaseLanguageModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableSerializable
from langchain_core.outputs import Generation, LLMResult
from pydantic import BaseModel, Field, ConfigDict
import requests
import json

class QwenClient(RunnableSerializable):
    """Qwen API client compatible with LangChain Runnable interface."""
    
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    def __init__(self, model: str = "qwen3-max", **kwargs):
        super().__init__()
        # Use object.__setattr__ to bypass Pydantic validation for dynamic attributes
        object.__setattr__(self, 'model_name', model)
        api_key = kwargs.get('api_key') or os.getenv('QWEN_API_KEY')
        if not api_key:
            raise ValueError("Qwen API key is required")
        object.__setattr__(self, 'api_key', api_key)
        
        # Store other parameters
        object.__setattr__(self, 'temperature', kwargs.get('temperature', 0.7))
        object.__setattr__(self, 'max_tokens', kwargs.get('max_tokens', 1024))
        object.__setattr__(self, 'base_url', kwargs.get('base_url', "https://dashscope.aliyuncs.com/api/v1"))
        
    def invoke(self, input_data: Any, config: Optional[Dict] = None) -> Any:
        """Invoke the Qwen API with the given input."""
        if isinstance(input_data, str):
            messages = [{"role": "user", "content": input_data}]
        elif isinstance(input_data, list):
            messages = []
            for msg in input_data:
                if isinstance(msg, HumanMessage):
                    messages.append({"role": "user", "content": msg.content})
                elif isinstance(msg, AIMessage):
                    messages.append({"role": "assistant", "content": msg.content})
                elif isinstance(msg, SystemMessage):
                    messages.append({"role": "system", "content": msg.content})
                else:
                    messages.append({"role": "user", "content": str(msg)})
        else:
            messages = [{"role": "user", "content": str(input_data)}]
            
        return self._call_api(messages)
    
    def _call_api(self, messages: List[Dict[str, str]]) -> str:
        """Make API call to Qwen."""
        url = f"{self.base_url}/services/aigc/text-generation/generation"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model_name,
            "input": {
                "messages": messages
            },
            "parameters": {
                "temperature": self.temperature,
                "max_tokens": self.max_tokens
            }
        }
        
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        result = response.json()
        return result['output']['text']
    
    def batch(self, inputs: List[Any], config: Optional[Dict] = None) -> List[Any]:
        """Batch invoke - call invoke for each input."""
        return [self.invoke(inp, config) for inp in inputs]
    
    def stream(self, input_data: Any, config: Optional[Dict] = None):
        """Stream response (not implemented for Qwen API)."""
        yield self.invoke(input_data, config)