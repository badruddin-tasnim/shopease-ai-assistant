# ShopEase AI Assistant

An AI-powered customer support chatbot for **ShopEase**, a fictional
online electronics store. The application uses an OpenRouter-hosted
language model and a Streamlit chat interface to answer questions about
ShopEase products and store policies.

## Features

-   **Conversational interface:** Chat with the assistant through a
    Streamlit UI.
-   **LLM integration:** Send conversation messages to a model through
    the OpenRouter API using the OpenAI Python SDK.
-   **Scoped responses:** A system prompt guides the assistant to answer
    ShopEase-related questions and avoid unsupported claims.
-   **Error handling:** Handles common API errors such as authentication
    failures, rate limits and connection problems.
-   **Logging:** Writes application logs to the terminal and
    `logs/app.log`, with rotating log files.
-   **Automated tests:** Uses pytest to test chatbot behavior, UI
    behavior and the integrated chat flow.
-   **LLM-based evaluation:** Evaluates responses for accuracy,
    groundedness and relevance using a separate evaluator prompt and
    dataset.

## Tech Stack

-   Python
-   Streamlit
-   OpenRouter API
-   OpenAI Python SDK
-   python-dotenv
-   pytest

## Project Structure

``` text
shopease-ai-assistant/
├── app.py
├── chatbot.py
├── prompts.py
├── logger.py
├── evaluation/
│   ├── __init__.py
│   ├── dataset.py
│   ├── evaluation_prompt.py
│   ├── evaluator.py
│   ├── runner.py
│   ├── test_evaluator.py
│   └── test_evaluator_llm.py
├── tests/
│   ├── test_app.py
│   ├── test_chatbot.py
│   └── test_integration.py
├── logs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Requirements

-   Python 3.10 or newer
-   An OpenRouter API key
-   Internet connection to access the model API

## Installation

1.  Clone the repository:

    ``` bash
    git clone https://github.com/badruddin-tasnim/shopease-ai-assistant.git
    cd shopease-ai-assistant
    ```

2.  Create and activate a virtual environment:

    **macOS / Linux**

    ``` bash
    python3 -m venv .venv
    source .venv/bin/activate
    ```

    **Windows (PowerShell)**

    ``` powershell
    py -m venv .venv
    .venv\Scripts\Activate.ps1
    ```

3.  Install the dependencies:

    ``` bash
    pip install -r requirements.txt
    ```

## Environment Setup

Create a `.env` file in the project root. You can use `.env.example` as
a template:

``` env
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=openrouter/free
EVALUATOR_MODEL=openrouter/free
```

Get an API key from [OpenRouter](https://openrouter.ai/keys).

Keep your actual `.env` file private. It is excluded from Git by
`.gitignore`. Never commit or share your API key.

The example model identifiers are configurable. Check OpenRouter for
current model availability and access.

## Run the Application

From the project root, run:

``` bash
streamlit run app.py
```

Streamlit will provide a local URL where you can open the chatbot in
your browser.

## Run Tests

Run the complete automated test suite:

``` bash
pytest -v
```

The tests cover the chatbot function, error handling, Streamlit UI
behavior, evaluation logic and the integrated chat flow. Tests mock the
external API where appropriate, so the test suite does not need to make
real model requests.

## Run LLM Evaluation

Run the evaluation workflow:

``` bash
python -m evaluation.runner
```

The evaluation runner sends the questions in `evaluation/dataset.py` to
the chatbot and evaluates the generated responses. It reports:

-   Accuracy
-   Groundedness
-   Relevance
-   Overall score
-   Responses that fall below the configured failure threshold

The LLM evaluator uses `EVALUATOR_MODEL` and requires a valid OpenRouter
API key. Evaluation scores are model-generated judgments, not a
guarantee of correctness. Review the response and evaluator reasoning
when interpreting results.

## Logging

Application logs are written to both the terminal and `logs/app.log`.
The file handler uses log rotation to limit the size of the active log
file and retain a configured number of backups.

Log files are excluded from Git. Do not add API keys or other secrets to
log messages.

## Notes

-   ShopEase is a fictional store used for this learning project.
-   The assistant should only state business policies that are
    explicitly provided in its system prompt or reference information.
-   Model availability, API limits and pricing are controlled by
    OpenRouter and may change.
