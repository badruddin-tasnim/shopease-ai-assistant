import pytest
import json

from unittest.mock import MagicMock

import evaluation.evaluator as evaluator

def test_evaluate_with_llm_success(monkeypatch):

    # Set dummy environment variables
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy_key")
    monkeypatch.setenv("EVALUATOR_MODEL", "dummy_model")

    # Create a mock OpenAI client
    mock_client = MagicMock()

    # Create a mock API response containing JSON
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "accuracy": 5,
        "groundedness": 5,
        "relevance": 4,
        "overall_score": 5,
        "reason": "The response is accurate and relevant."
})

    # Configure the mock client to return that response
    mock_client.chat.completions.create.return_value = mock_response

    # Replace evaluator.OpenAI with the mock
    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(evaluator, "OpenAI", mock_openai)


    # Call evaluate_with_llm()
    result = evaluator.evaluate_with_llm(
        question="How long does delivery take?",
        reference="Standard delivery takes 3-5 business days.",
        response="Delivery takes 3-5 business days.",
        expected_behavior="The response should be accurate and relevant to the reference answer."
    )

    mock_openai.assert_called_once_with(
        base_url="https://openrouter.ai/api/v1",
        api_key="dummy_key"
    )

    # Verify that the returned result is a Python dictionary
    assert isinstance(result, dict)

    # Verify the accuracy score is 5
    assert result["accuracy"] == 5

    # Verify the API request was made exactly once
    mock_client.chat.completions.create.assert_called_once()


def test_evaluate_with_llm_invalid_json(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy_key")
    monkeypatch.setenv("EVALUATOR_MODEL", "dummy_model")

    mock_client = MagicMock()

    mock_response = MagicMock()
    mock_response.choices[0].message.content = "This is not valid JSON"

    mock_client.chat.completions.create.return_value = mock_response

    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(evaluator, "OpenAI", mock_openai)

    with pytest.raises(json.JSONDecodeError):
        evaluator.evaluate_with_llm(
            question="How long does delivery take?",
            reference="Standard delivery takes 3-5 business days.",
            response="Delivery takes 3-5 business days.",
            expected_behavior="The response should be accurate and relevant to the reference answer."
        )

    mock_openai.assert_called_once_with(
        base_url="https://openrouter.ai/api/v1",
        api_key="dummy_key"
    )

    mock_client.chat.completions.create.assert_called_once()


def test_evaluate_with_llm_api_error(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy_key")
    monkeypatch.setenv("EVALUATOR_MODEL", "dummy_model")

    mock_client = MagicMock()

    mock_client.chat.completions.create.side_effect = Exception("API request failed")

    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(evaluator, "OpenAI", mock_openai)

    with pytest.raises(Exception, match="API request failed"):
        evaluator.evaluate_with_llm(
            question="How long does delivery take?",
            reference="Standard delivery takes 3-5 business days.",
            response="Delivery takes 3-5 business days.",
            expected_behavior="The response should be accurate and relevant to the reference answer."
        )

    mock_openai.assert_called_once_with(
        base_url="https://openrouter.ai/api/v1",
        api_key="dummy_key"
    )

    mock_client.chat.completions.create.assert_called_once()


def test_evaluate_with_llm_missing_api_key(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setenv("EVALUATOR_MODEL", "dummy_model")

    # Prevent loading the actual .env file
    monkeypatch.setattr(evaluator, "load_dotenv", lambda: None)

    mock_openai = MagicMock()
    monkeypatch.setattr(evaluator, "OpenAI", mock_openai)

    with pytest.raises(ValueError, match="API key is not found"):
        evaluator.evaluate_with_llm(
            question="How long does delivery take?",
            reference="Standard delivery takes 3-5 business days.",
            response="Delivery takes 3-5 business days.",
            expected_behavior="The response should be accurate and relevant to the reference answer."
        )

    mock_openai.assert_not_called()


def test_evaluate_with_llm_missing_model(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy_key")
    monkeypatch.delenv("EVALUATOR_MODEL", raising=False)

    # Prevent loading the actual .env file
    monkeypatch.setattr(evaluator, "load_dotenv", lambda: None)

    mock_openai = MagicMock()
    monkeypatch.setattr(evaluator, "OpenAI", mock_openai)

    with pytest.raises(ValueError, match="Evaluator model is not found"):
        evaluator.evaluate_with_llm(
            question="How long does delivery take?",
            reference="Standard delivery takes 3-5 business days.",
            response="Delivery takes 3-5 business days.",
            expected_behavior="The response should be accurate and relevant to the reference answer."
        )

    mock_openai.assert_not_called()


def test_evaluate_with_llm_missing_fields(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy_key")
    monkeypatch.setenv("EVALUATOR_MODEL", "dummy_model")

    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "accuracy": 5,
        "overall_score": 4,
        "reason": "Good response."
    })

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(evaluator, "OpenAI", mock_openai)

    with pytest.raises(ValueError, match="Incomplete evaluation response"):
        evaluator.evaluate_with_llm("Question", "Reference", "Response", "The response should be accurate and relevant to the reference answer.")


def test_evaluate_with_llm_invalid_score(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy_key")
    monkeypatch.setenv("EVALUATOR_MODEL", "dummy_model")

    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "accuracy": 6,
        "groundedness": 5,
        "relevance": 4,
        "overall_score": 5,
        "reason": "Good response."
    })

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(evaluator, "OpenAI", mock_openai)

    with pytest.raises(ValueError, match="accuracy must be an integer"):
        evaluator.evaluate_with_llm("Question", "Reference", "Response", "The response should be accurate and relevant to the reference answer.")


def test_evaluate_with_llm_invalid_score_type(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy_key")
    monkeypatch.setenv("EVALUATOR_MODEL", "dummy_model")

    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "accuracy": True,
        "groundedness": 5,
        "relevance": 4,
        "overall_score": 5,
        "reason": "Good response."
    })

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(evaluator, "OpenAI", mock_openai)

    with pytest.raises(ValueError, match="accuracy must be an integer"):
        evaluator.evaluate_with_llm("Question", "Reference", "Response", "The response should be accurate and relevant to the reference answer.")


@pytest.mark.parametrize("reason", ["", "   ", 123, None])
def test_evaluate_with_llm_invalid_reason(monkeypatch, reason):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy_key")
    monkeypatch.setenv("EVALUATOR_MODEL", "dummy_model")

    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "accuracy": 5,
        "groundedness": 5,
        "relevance": 4,
        "overall_score": 5,
        "reason": reason
    })

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(evaluator, "OpenAI", mock_openai)

    with pytest.raises(ValueError, match="Reason must be a non-empty string"):
        evaluator.evaluate_with_llm("Question", "Reference", "Response", "The response should be accurate and relevant to the reference answer.")


def test_evaluate_with_llm_includes_expected_behavior(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy_key")
    monkeypatch.setenv("EVALUATOR_MODEL", "dummy_model")

    mock_client = MagicMock()

    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "accuracy": 5,
        "groundedness": 5,
        "relevance": 5,
        "overall_score": 5,
        "reason": "Good response."
    })

    mock_client.chat.completions.create.return_value = mock_response

    monkeypatch.setattr(
        evaluator,
        "OpenAI",
        MagicMock(return_value=mock_client)
    )

    expected_behavior = "Do not invent a refund policy."

    evaluator.evaluate_with_llm(
        question="What is your refund policy?",
        reference="Refund policy information is not available.",
        response="We don't have a confirmed refund policy.",
        expected_behavior=expected_behavior
    )

    # Get the messages sent to the API
    call_args = mock_client.chat.completions.create.call_args
    messages = call_args.kwargs["messages"]

    # Check whether expected_behavior was included
    assert expected_behavior in messages[1]["content"]
