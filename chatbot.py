import os
from logger import logger
from dotenv import load_dotenv
from openai import OpenAI

from prompts import SYSTEM_PROMPT

load_dotenv()


def chat(messages):
    logger.info("Chat request received")

    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        logger.error("OpenRouter API key is missing")
        raise ValueError("OpenRouter API key is missing.")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key
    )

    try:
        logger.info("Sending request to OpenRouter")

        response = client.chat.completions.create(
            model=os.getenv("OPENROUTER_MODEL"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *messages
            ]
        )

        content = response.choices[0].message.content

        if not content or not content.strip():
            logger.warning("API returned an empty response")
            raise ValueError("API returned an empty response. No result generated.")

        logger.info("Chat response generated successfully")

        return content.strip()

    except Exception:
        logger.exception("Chat request failed")
        raise
