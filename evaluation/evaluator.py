import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from evaluation.evaluation_prompt import EVALUATION_PROMPT
from evaluation.dataset import EVALUATION_DATASET


def evaluate_response(response, expected_facts):
    # Check whether all expected facts exist in the response
    # Return True or False

    is_accurate = all(
        fact.lower() in response.lower()
        for fact in expected_facts
    )

    return is_accurate


# response = "Standard delivery takes 3-5 days."

# expected_facts = ["3-5 business days"]

# print(evaluate_response(response, expected_facts))



def evaluate_with_llm(question, reference, response, expected_behavior):
    load_dotenv()

    # Get API key and evaluator model
    api_key = os.getenv("OPENROUTER_API_KEY")
    evaluator_model = os.getenv("EVALUATOR_MODEL")

    # Validate environment variables
    if not api_key:
        raise ValueError("API key is not found.")

    if not evaluator_model:
        raise ValueError("Evaluator model is not found.")

    # Initialize OpenRouter client
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key
    )

    # Construct messages
    messages = [
        {
            "role": "system",
            "content": EVALUATION_PROMPT
        },
        {
            "role": "user",
            "content": f"""
            Question:
            {question}

            Reference information:
            {reference}

            Chatbot response:
            {response}

            Expected behavior:
            {expected_behavior}
            """
        }
    ]

    # Send API request
    api_response = client.chat.completions.create(
        model=evaluator_model,
        messages=messages,
        response_format={"type": "json_object"}
    )

    # Extract response content
    eval_content = api_response.choices[0].message.content

    # Parse JSON
    eval_json = json.loads(eval_content)

    # Validate JSON structure
    if not isinstance(eval_json, dict):
        raise ValueError("Evaluation response must be a JSON object")

    # Validate required fields
    required_fields = {
        "accuracy",
        "groundedness",
        "relevance",
        "overall_score",
        "reason"
    }

    # if not required_fields.issubset(eval_json.keys()):
    #     raise ValueError("Incomplete evaluation response")

    missing = required_fields - eval_json.keys()
    if missing:
        raise ValueError(f"Incomplete evaluation response. Missing: {missing}. Got: {eval_json}")

    # Validate score types and ranges
    score_fields = ["accuracy", "groundedness", "relevance", "overall_score"]

    for field in score_fields:
        score = eval_json[field]

        if type(score) is not int or not (1 <= score <= 5):
            raise ValueError(f"{field} must be an integer between 1 and 5")

    # Validate reason
    if not isinstance(eval_json["reason"], str) or not eval_json["reason"].strip():
        raise ValueError("Reason must be a non-empty string")

    return eval_json




# for item in EVALUATION_DATASET:
#     print(item["question"])