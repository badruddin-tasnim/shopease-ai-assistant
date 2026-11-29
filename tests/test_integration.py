from unittest.mock import MagicMock
from streamlit.testing.v1 import AppTest

import chatbot

def test_complete_chat_flow(monkeypatch):

    # Set dummy environment variables
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_MODEL", "openrouter/free")

    # Create a mock API response
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Your order is being processed."

    # Create a mock OpenAI client
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    # Replace chatbot.OpenAI with a mock returning mock_client
    mock_openai = MagicMock(return_value=mock_client)
    monkeypatch.setattr(chatbot, "OpenAI", mock_openai)

    # Run the actual Streamlit application
    at = AppTest.from_file("../app.py").run()

    # Simulate the user sending a message
    at.chat_input[0].set_value("What is my order status?").run()

    # Verify the assistant response appears in the UI
    assert any(
        element.value == "Your order is being processed."
        for element in at.markdown
    )

    # Verify the API request was made exactly once
    mock_client.chat.completions.create.assert_called_once()


