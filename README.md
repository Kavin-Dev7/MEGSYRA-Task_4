MEG-AGENT – Tool-Using AI Agent

Overview

MEG-AGENT is an AI-powered tool-using agent that understands user requests and selects suitable tools to execute tasks.

Features

- AI-based tool selection
- Mathematical calculations
- Text analysis
- AI-powered text summarization
- General AI question answering
- Execution history dashboard

Technologies Used

- Python
- Streamlit
- Google Gemini API
- Python AST
- Regular Expressions
- Python-dotenv

Available Tools

1. Calculator
2. Text Analysis
3. Text Summarization
4. General AI

How It Works

1. The user submits a request.
2. Gemini AI identifies the appropriate tool.
3. The application executes the selected function.
4. The result is displayed on the dashboard.
5. Execution history is maintained during the session.

Installation

pip install streamlit google-genai python-dotenv

API Configuration

Create a ".env" file containing:

GEMINI_API_KEY=your_api_key_here

Never upload your actual API key or ".env" file.

Run the Application

streamlit run task4_ai_agent.py

Project Status

Successfully developed and tested.

Author

Kavin

Internship: Megsyra Solutions
