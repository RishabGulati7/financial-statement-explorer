import os
from functools import lru_cache
from typing import TypeVar

from anthropic import Anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

def get_model_name() -> str:
    return os.environ["CLAUDE_MODEL"]


# One shared client: it is thread-safe and reuses connections across calls.
@lru_cache(maxsize=1)
def get_llm_client() -> Anthropic:

    client = Anthropic(
        api_key=os.environ["ANTHROPIC_API_KEY"],
        max_retries=3,
        timeout=600.0   
    )

    return client

T = TypeVar("T", bound=BaseModel)

def generate_structured_output(
  system_prompt: str,
  user_prompt: str,
  output_schema: type[T],
  max_tokens: int = 4096      
) -> T:

    client = get_llm_client()

    '''
    Claude natively supports structured outputs using Pydantic schemas. 
    The SDK converts your Pydantic model into a JSON schema, constrains 
    the model's output, and validates the returned response against your model
    '''

    response = client.messages.parse(
        model=get_model_name(),
        max_tokens=max_tokens,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        output_format=output_schema
    )

    if (
        response.stop_reason != "end_turn"
        or response.parsed_output is None
    ):
        raise RuntimeError(
            f"Incomplete structured response: "
            f"{response.stop_reason}"
        )

    return response.parsed_output

