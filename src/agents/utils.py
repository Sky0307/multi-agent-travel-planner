"""Utility functions for agents - token counting and LLM calls"""
import os
import json
from typing import Optional, Dict, Any
from openai import OpenAI
import tiktoken
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Model configuration from environment or defaults
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.3"))

# Lazy-load OpenAI client (only when needed)
_client = None


def get_client():
    """Get or initialize OpenAI client"""
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY not set. Please add it to your .env file.\n"
                "Get your API key from: https://platform.openai.com/api-keys"
            )
        _client = OpenAI(api_key=api_key)
    return _client


def count_tokens(text: str, model: str = "gpt-4o-mini") -> int:
    """
    Count tokens in a text string using tiktoken.

    Args:
        text: Text to count tokens for
        model: Model name for encoding

    Returns:
        Number of tokens
    """
    try:
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except Exception as e:
        # Fallback: rough estimate (4 chars per token)
        return len(text) // 4


def call_llm(
    system_prompt: str,
    user_message: str,
    agent_id: str,
    max_tokens: int = 400,
    temperature: float = TEMPERATURE,
    model: str = MODEL
) -> Dict[str, Any]:
    """
    Call OpenAI LLM and track token usage.

    Args:
        system_prompt: System prompt for the agent
        user_message: User message/input
        agent_id: Agent identifier for logging
        max_tokens: Maximum tokens in response
        temperature: Sampling temperature
        model: Model to use

    Returns:
        Dictionary with response, token counts, and cost
    """
    # Count input tokens
    input_tokens = count_tokens(system_prompt) + count_tokens(user_message)

    try:
        # Call OpenAI API
        response = get_client().chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=max_tokens,
            temperature=temperature
        )

        # Extract response
        content = response.choices[0].message.content
        output_tokens = count_tokens(content)

        # Calculate cost (gpt-4o-mini rates: $0.150/1M input, $0.600/1M output)
        input_cost = (input_tokens * 0.150) / 1_000_000
        output_cost = (output_tokens * 0.600) / 1_000_000
        total_cost = input_cost + output_cost

        # Log token usage
        print(f"[{agent_id}] Input: {input_tokens} tokens | Output: {output_tokens} tokens | Cost: ${total_cost:.6f}")

        return {
            "response": content,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "cost": total_cost,
            "success": True
        }

    except Exception as e:
        print(f"[{agent_id}] ERROR: {str(e)}")
        return {
            "response": None,
            "error": str(e),
            "input_tokens": input_tokens,
            "output_tokens": 0,
            "total_tokens": input_tokens,
            "cost": 0.0,
            "success": False
        }


def parse_json_response(response: str) -> Optional[Dict[str, Any]]:
    """
    Parse JSON response from LLM, with error handling.

    Args:
        response: Response string from LLM

    Returns:
        Parsed JSON dict or None if parsing fails
    """
    try:
        # Try to parse as JSON
        return json.loads(response)
    except json.JSONDecodeError:
        # Try to extract JSON from markdown code blocks
        if "```json" in response:
            try:
                start = response.find("```json") + 7
                end = response.find("```", start)
                json_str = response[start:end].strip()
                return json.loads(json_str)
            except:
                pass
        elif "```" in response:
            try:
                start = response.find("```") + 3
                end = response.find("```", start)
                json_str = response[start:end].strip()
                return json.loads(json_str)
            except:
                pass

        print(f"WARNING: Failed to parse JSON response: {response[:100]}...")
        return None