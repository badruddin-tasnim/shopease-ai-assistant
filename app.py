import streamlit as st
from openai import (
    AuthenticationError,
    RateLimitError,
    APIConnectionError,
    InternalServerError
)

from chatbot import chat

from logger import logger

# Page configuration
st.set_page_config(
    page_title="ShopEase AI Assistant",
    page_icon="🛒"
)

st.title("ShopEase AI Assistant")
st.caption("Your personal customer support assistant.")

# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Accept user input
user_input = st.chat_input("Ask ShopEase something...")

if user_input:
    logger.info("User submitted a message")

    # Store user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # Display user message
    with st.chat_message("user"):
        st.write(user_input)

    # Generate assistant response
    try:
        with st.spinner("ShopEase is thinking..."):

            assistant_response = chat(
                st.session_state.messages
            )

        # Store assistant response
        st.session_state.messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        # Display assistant response
        with st.chat_message("assistant"):
            st.write(assistant_response)

    except AuthenticationError:
        logger.error("API authentication failed")
        st.error("Invalid API key. Please check your configuration.")

    except RateLimitError:
        logger.warning("API rate limit reached")
        st.error("API rate limit reached. Please try again later.")

    except APIConnectionError:
        logger.error("Unable to connect to the API")
        st.error("Unable to connect to the API. Check your internet connection.")

    except InternalServerError:
        logger.critical("The AI service is temporarily unavailable.")
        st.error("The AI service is temporarily unavailable. Please try again.")

    except Exception as e:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred.")
        # st.exception(e)  # Useful during development