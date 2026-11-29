from unittest.mock import MagicMock
import chatbot
from streamlit.testing.v1 import AppTest

from openai import RateLimitError

def test_app_renders():
    at = AppTest.from_file("../app.py").run()

    # Verify the application title
    assert at.title[0].value == "ShopEase AI Assistant"

    # Verify no unexpected exception occurred
    assert not at.exception

def test_user_can_send_message(monkeypatch):

    # Create a mock chat function
    received_messages = []

    def mock_chat(messages):
        received_messages.append(messages.copy())
        return "Hello from ShopEase!"
        
    # Replace chatbot.chat with the mock
    monkeypatch.setattr(chatbot, "chat", mock_chat)

    # Run the Streamlit application
    at = AppTest.from_file("../app.py").run()

    # Simulate user entering a message
    at.chat_input[0].set_value("Hello ShopEase!").run()

    # Verify chat() was called with the correct conversation
    assert received_messages == [[
    {"role": "user", "content": "Hello ShopEase!"}
    ]]

    # Verify assistant response appears in the UI
    assert any(
        element.value == "Hello from ShopEase!"
        for element in at.markdown
    )

def test_app_displays_rate_limit_error(monkeypatch):
    # Create a mock chat function that raises RateLimitError
    mock_chat = MagicMock(
        side_effect=RateLimitError(
            message="API rate limit reached",
            response=MagicMock(),
            body=MagicMock()
        )
    )

    # Replace chatbot.chat with the mock
    monkeypatch.setattr(chatbot, "chat", mock_chat)

    # Run the Streamlit application
    at = AppTest.from_file("../app.py").run()

    # Simulate user sending a message
    at.chat_input[0].set_value("Hello ShopEase!").run()

    # Verify that the expected error message appears
    assert any(
        "API rate limit reached" in element.value
        for element in at.error
    )