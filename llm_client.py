import os
import json
import re
import asyncio
from openai import AsyncOpenAI, RateLimitError, BadRequestError
from dotenv import load_dotenv

load_dotenv()

client = AsyncOpenAI(
    base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

DEFAULT_MODEL = "meta-llama/llama-3-8b-instruct:free"  # 统一默认可用模型

async def call_llm(
    prompt: str,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.2,
    json_mode: bool = False,
    max_retries: int = 3,
) -> str:
    """Asynchronous LLM call with JSON mode support, retries on rate limits."""
    kwargs = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    for attempt in range(max_retries):
        try:
            response = await client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
        except RateLimitError as e:
            if attempt == max_retries - 1:
                raise
            wait = 2 ** attempt
            print(f"[Rate limit] Retrying in {wait}s...")
            await asyncio.sleep(wait)
        except BadRequestError as e:
            error_str = str(e)
            if json_mode and "JSON mode" in error_str:
                print(f"[Warning] Model {model} doesn't support JSON mode, retrying without it...")
                kwargs.pop("response_format", None)
                try:
                    response = await client.chat.completions.create(**kwargs)
                    content = response.choices[0].message.content
                    # Extract JSON object from text fallback
                    json_match = re.search(r'\{.*\}', content, re.DOTALL)
                    if json_match:
                        return json_match.group(0)
                    return content
                except Exception:
                    raise e
            else:
                raise
    return ""  # Should never reach here