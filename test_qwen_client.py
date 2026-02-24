#!/usr/bin/env python3
"""
Test script for QwenClient functionality.
"""

import os
from tradingagents.llm_clients.qwen_client import QwenClient

def test_qwen_client():
    """Test QwenClient initialization and basic functionality."""
    print("🧪 Testing QwenClient...")
    
    # Set API key from environment or use default
    api_key = os.getenv("QWEN_API_KEY", "sk-7d9b6c8a5e4f3d2c1b0a9f8e7d6c5b4a")
    
    try:
        # Initialize QwenClient
        client = QwenClient(
            model="qwen3-max",
            api_key=api_key
        )
        
        print("✅ QwenClient initialized successfully!")
        print(f"   Model: {client.model}")
        print(f"   Base URL: {client.base_url}")
        
        # Test model validation
        if client.validate_model():
            print("✅ Model validation passed!")
        else:
            print("⚠️  Model validation failed (but may still work)")
        
        # Get LLM instance
        llm = client.get_llm()
        print("✅ LLM instance created successfully!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_qwen_client()