import os
from typing import Optional
from .qwen_client import QwenClient

def create_llm_client(
    model: str = "qwen3-max",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None
) -> QwenClient:
    """
    Create LLM client based on configuration.
    Currently only supports Qwen models.
    """
    if api_key is None:
        api_key = os.getenv("QWEN_API_KEY")
        if not api_key:
            raise ValueError("QWEN_API_KEY environment variable not set")
    
    if base_url is None:
        base_url = os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/api/v1")
    
    return QwenClient(
        model=model,
        api_key=api_key,
        base_url=base_url
    )