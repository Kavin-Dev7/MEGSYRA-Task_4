import streamlit as st
from google import genai
from dotenv import load_dotenv
import os
import ast
import operator
import re

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="MEG-AGENT | AI Task Assistant",
    page_icon="🤖",
    layout="wide"
)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.5-flash-lite"

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.main {
    background-color: #101827;
}
.block-container {
    padding-top: 2rem;
}
.hero {
    background: linear-gradient(120deg, #312e81, #0e7490);
    padding: 30px;
    border-radius: 16px;
    margin-bottom: 25px;
}
.hero h1 {
    color: white;
    font-size: 38px;
}
.hero p {
    color: #dbeafe;
    font-size: 16px;
}
div.stButton > button {
    width: 100%;
    border-radius: 9px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>🤖 MEG-AGENT</h1>
    <p>Intelligent Tool-Using AI Agent</p>
</div>
""", unsafe_allow_html=True)

# ---------------- SAFE CALCULATOR ----------------

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod
}

def calculate(expression):

    def evaluate(node):

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.UnaryOp):
            if isinstance(node.op, ast.UAdd):
                return +evaluate(node.operand)
            if isinstance(node.op, ast.USub):
                return -evaluate(node.operand)

        if isinstance(node, ast.BinOp):
            operation = OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operation")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent is too large")

            return operation(left, right)

        raise ValueError("Invalid mathematical expression")

    if len(expression) > 100:
        raise ValueError("Expression is too long")

    tree = ast.parse(expression, mode="eval")

    return evaluate(tree.body)


# ---------------- TOOL 1: TEXT ANALYSIS ----------------

def analyze_text(text):

    words = re.findall(r"\b[\w'-]+\b", text)

    sentences = [
        sentence.strip()
        for sentence in re.split(r"[.!?]+", text)
        if sentence.strip()
    ]

    return {
        "words": len(words),
        "characters": len(text),
        "sentences": len(sentences)
    }


# ---------------- TOOL 2: TEXT SUMMARIZATION ----------------

def summarize_text(client, text):

    prompt = f"""
Summarize the following text clearly.

Keep the important information.
Use short bullet points.
Do not invent information.

TEXT:
{text[:12000]}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text


# ---------------- TOOL SELECTION ----------------

def choose_tool(client, request):

    prompt = f"""
You are a tool-selection controller.

Choose exactly ONE tool for the user's request.

Available tools:

CALCULATOR:
For mathematical calculations.

TEXT_ANALYSIS:
For counting words, sentences and characters.

SUMMARIZER:
For summarizing supplied text.

GENERAL:
For other questions.

Return only one of:
CALCULATOR
TEXT_ANALYSIS
SUMMARIZER
GENERAL

USER REQUEST:
{request}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    selected = response.text.strip().upper()

    allowed = [
        "CALCULATOR",
        "TEXT_ANALYSIS",
        "SUMMARIZER",
        "GENERAL"
    ]

    return selected if selected in allowed else "GENERAL"


# ---------------- AGENT EXECUTION ----------------

def run_agent(client, request, text_input):

    selected_tool = choose_tool(
        client,
        request
    )

    if selected_tool == "CALCULATOR":

        try:
            result = calculate(request)

            return selected_tool, str(result)

        except Exception as error:
            return selected_tool, f"Calculation error: {error}"

    elif selected_tool == "TEXT_ANALYSIS":

        if not text_input.strip():
            return selected_tool, "Please provide text for analysis."

        result = analyze_text(text_input)

        output = f"""
Text Analysis Results

Words: {result['words']}
Sentences: {result['sentences']}
Characters: {result['characters']}
"""

        return selected_tool, output

    elif selected_tool == "SUMMARIZER":

        if not text_input.strip():
            return selected_tool, "Please provide text to summarize."

        if len(text_input) > 12000:
            return selected_tool, "Please provide text shorter than 12,000 characters."

        result = summarize_text(
            client,
            text_input
        )

        return selected_tool, result

    else:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=request
        )

        return selected_tool, response.text


# ---------------- SESSION STATE ----------------

if "history" not in st.session_state:
    st.session_state.history = []

# ---------------- SIDEBAR ----------------

st.sidebar.title("⚙️ Agent Control Panel")

st.sidebar.info(
    "MEG-AGENT understands requests and "
    "selects suitable tools."
)

st.sidebar.markdown("---")

st.sidebar.metric(
    "Tasks Executed",
    len(st.session_state.history)
)

if st.sidebar.button("Clear Execution History"):
    st.session_state.history = []
    st.rerun()

# ---------------- MAIN DASHBOARD ----------------

left, right = st.columns([2, 1])

with left:
    st.subheader("🧠 Agent Workspace")
    st.write("Submit a request and let the agent select a tool.")

with right:
    st.subheader("⚡ Available Tools")
    st.write("1. Calculator")
    st.write("2. Text Analysis")
    st.write("3. Summarizer")
    st.write("4. General AI")

st.divider()

# ---------------- USER INPUT ----------------

request = st.text_input(
    "Enter your task",
    placeholder="Example: Calculate 25 * 4 + 10"
)

text_input = st.text_area(
    "Supporting text (if required)",
    placeholder="Paste text here for analysis or summarization...",
    height=150
)

if st.button("🚀 Execute Agent"):

    if not request.strip():

        st.warning("Please enter a task.")

    elif not API_KEY:

        st.error(
            "Gemini API key not found. "
            "Please check your .env file."
        )

    else:

        try:

            with st.spinner(
                "Agent is understanding your request and selecting a tool..."
            ):

                client = genai.Client(
                    api_key=API_KEY
                )

                tool, result = run_agent(
                    client,
                    request,
                    text_input
                )

                st.session_state.history.append({
                    "request": request,
                    "tool": tool,
                    "result": result
                })

            st.success("Task execution completed!")

        except Exception as error:

            st.error(
                f"Agent execution failed: {error}"
            )

# ---------------- RESULTS ----------------

if st.session_state.history:

    st.markdown("---")
    st.subheader("📋 Execution Results")

    for item in reversed(st.session_state.history):

        with st.container(border=True):

            st.markdown(
                f"**User Request:** {item['request']}"
            )

            st.markdown(
                f"**Selected Tool:** `{item['tool']}`"
            )

            st.markdown("**Agent Output:**")

            st.write(item["result"])

# ---------------- FOOTER ----------------

st.markdown("---")

st.caption(
    "MEG-AGENT | MEGSYRA AI Internship Task 4 | "
    "Python • Streamlit • Google Gemini"
)