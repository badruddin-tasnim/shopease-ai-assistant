
import pytest
from unittest.mock import MagicMock

import chatbot
from prompts import SYSTEM_PROMPT
from openai import RateLimitError


def test_chat_sends_correct_request(monkeypatch):
    # Set environment variables
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_MODEL", "openrouter/free")

    # Create mock client and response
    mock_client = MagicMock()

    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Hello from ShopEase!"

    mock_client.chat.completions.create.return_value = mock_response

    # Replace chatbot.OpenAI with the mock
    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(chatbot, "OpenAI", mock_openai)

    # Call chatbot.chat() with sample conversation
    result = chatbot.chat([
        {"role": "user", "content": "Hello"}
    ])

    # Verify client initialization
    mock_openai.assert_called_once_with(
        base_url="https://openrouter.ai/api/v1",
        api_key="test-key"
    )

    # Verify API request parameters
    mock_client.chat.completions.create.assert_called_once_with(
        model="openrouter/free",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Hello"}
        ]
    )

    # Verify returned response
    assert result == "Hello from ShopEase!"

def test_chat_handles_api_error(monkeypatch):
    # Set dummy environment variables
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_MODEL", "openrouter/free")

    # Create mock client
    mock_client = MagicMock()

    # Simulate API error
    mock_client.chat.completions.create.side_effect = Exception("API request failed")

    # Replace chatbot.OpenAI with the mock
    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(chatbot, "OpenAI", mock_openai)

    # Verify the result
    with pytest.raises(Exception, match="API request failed"):
        chatbot.chat([
        {"role": "user", "content": "Hello"}
    ])

def test_chat_returns_response(monkeypatch):

    # Set dummy environment variables
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_MODEL", "openrouter/free")

    # Create a mock client
    mock_client = MagicMock()

    # Define the simulated API response
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Hello from ShopEase!"

    mock_client.chat.completions.create.return_value = mock_response

    # Replace the real OpenAI client with our mock
    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(chatbot, "OpenAI", mock_openai)

    # Call the actual chatbot function
    result = chatbot.chat([
        {"role": "user", "content": "Hello"}
    ])

    # Verify the result
    assert result == "Hello from ShopEase!"

def test_chat_raises_error_without_api_key(monkeypatch):
    # remove api key
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    with pytest.raises(ValueError, match="OpenRouter API key is missing"):
        chatbot.chat([
            {"role": "user", "content": "Hello"}
        ])

# def test_api_return_empty_response(monkeypatch):
#     # Set dummy environment variables
#     monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
#     monkeypatch.setenv("OPENROUTER_MODEL", "openrouter/free")

#     # Create a mock client
#     mock_client = MagicMock()

#     # Define the simulated API response
#     mock_response = MagicMock()
#     mock_response.choices[0].message.content = ""

#     mock_client.chat.completions.create.return_value = mock_response

#     # Replace the real OpenAI client with our mock
#     mock_openai = MagicMock(return_value=mock_client)
#     monkeypatch.setattr(chatbot, "OpenAI", mock_openai)

#     # Call the actual chatbot function
#     with pytest.raises(ValueError, match="API returned an empty response"):
#         chatbot.chat([
#             {"role": "user", "content": "Hello"}
#         ])


@pytest.mark.parametrize("content", ["", None, "   "])
def test_chat_rejects_empty_responses(monkeypatch, content):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_MODEL", "openrouter/free")

    mock_client = MagicMock()
    mock_response = MagicMock()

    mock_response.choices[0].message.content = content
    mock_client.chat.completions.create.return_value = mock_response

    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(chatbot, "OpenAI", mock_openai)

    with pytest.raises(ValueError, match="API returned an empty response"):
        chatbot.chat([
            {"role": "user", "content": "Hello"}
        ])


def test_rate_limit_error(monkeypatch):
    # Set dummy environment variables
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_MODEL", "openrouter/free")

    # Create mock client
    mock_client = MagicMock()

    # Simulate API error
    mock_client.chat.completions.create.side_effect = RateLimitError(message="API rate limit reached. Please try again later.", response=MagicMock(), body=MagicMock())  

    # Replace chatbot.OpenAI with the mock
    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(chatbot, "OpenAI", mock_openai)

    # Verify the result
    with pytest.raises(RateLimitError, match="API rate limit reached. Please try again later."):
        chatbot.chat([
        {"role": "user", "content": "Hello"}
    ])

# def test_api_returns_none(monkeypatch):
#     monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
#     monkeypatch.setenv("OPENROUTER_MODEL", "openrouter/free")

#     mock_client = MagicMock()

#     mock_response = MagicMock()
#     mock_response.choices[0].message.content = None

#     mock_client.chat.completions.create.return_value = mock_response

#     mock_openai = MagicMock(return_value=mock_client)
#     monkeypatch.setattr(chatbot, "OpenAI", mock_openai)

#     with pytest.raises(
#         ValueError,
#         match="API returned an empty response"
#     ):
#         chatbot.chat([
#             {"role": "user", "content": "Hello"}
#         ])