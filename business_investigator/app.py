
import streamlit as st
import requests
import json
import os

MODEL = "llama3.2:3b"
MEMORY_FILE = "agent_memory.json"

# ---------------- BUSINESS DATA ----------------

DATA = {
    "revenue": {"last_month": 820000, "previous_month": 1000000},
    "regions": {"North": -5, "South": -8, "East": -30, "West": -10},
    "products": {"A": -5, "B": -12, "C": -35},
    "customer_risk": "Top 5 customers contributed 40% of lost revenue"
}

TOOLS = {
    "revenue": lambda: DATA["revenue"],
    "region": lambda: DATA["regions"],
    "product": lambda: DATA["products"],
    "customer": lambda: DATA["customer_risk"]
}

# ---------------- LOCAL LLM ----------------

def ask_llm(prompt):
    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "options": {"num_ctx": 4096},
            "stream": False
        },
        timeout=180
    )
    if not response.ok:
        raise requests.HTTPError(
            f"Ollama returned HTTP {response.status_code}: {response.text}",
            response=response
        )
    return response.json()["message"]["content"]

# ---------------- MEMORY ----------------

def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {"lesson": ""}

    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        contents = f.read()
    if not contents.strip():
        return {"lesson": ""}
    return json.loads(contents)

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

# ---------------- CHAT ----------------

def answer_question(question, history):
    memory = load_memory()
    conversation = "\n".join(
        f"{'User' if message['role'] == 'user' else 'Assistant'}: {message['content']}"
        for message in history
    )
    prompt = f"""
    You are a business investigation agent answering a user's questions.
    Use only the business data and saved agent lesson below. Do not invent facts.
    If the evidence is insufficient, say what is missing.

    Business data: {json.dumps(DATA)}
    Saved agent lesson: {memory['lesson'] or 'No previous lesson'}

    Conversation so far:
    {conversation or 'No previous messages'}

    User's latest question: {question}
    """
    return ask_llm(prompt)

# ---------------- AGENT ----------------

def run_agent():
    memory = load_memory()

    st.subheader("1. PLAN")

    prompt = f"""
    You are a business investigation agent.
    CEO request: Investigate the revenue drop and suggest 3 actions.
    Available tools: revenue, region, product, customer.
    Previous lesson: {memory['lesson'] or 'No previous lesson'}.

    Return ONLY a JSON list of tool names in investigation order.
    Example: ["revenue", "region", "product", "customer"]
    """

    try:
        plan_text = ask_llm(prompt)
        plan = json.loads(plan_text)
        plan = [tool for tool in plan if tool in TOOLS]
    except Exception:
        plan = ["revenue", "region", "product", "customer"]

    # Ensure every tool runs once, even if the small model omits one
    plan = list(dict.fromkeys(plan + list(TOOLS.keys())))

    # Use the saved lesson to alter the next run's order
    if memory["lesson"]:
        plan.remove("product")
        plan.insert(0, "product")

    st.write("Agent plan:", plan)

    st.subheader("2. ANALYZE")
    results = {}

    for tool in plan:
        with st.status(f"Running tool: {tool}", expanded=True):
            results[tool] = TOOLS[tool]()
            st.write(results[tool])

    st.subheader("3. REFLECT")

    reflection_prompt = f"""
    You investigated a revenue drop using these results:
    {json.dumps(results)}

    Identify the most useful investigation lesson for next time.
    Return one short, practical sentence.
    """

    lesson = ask_llm(reflection_prompt)
    memory["lesson"] = lesson
    save_memory(memory)

    st.success("Agent saved a lesson to persistent memory.")
    st.write("Memory:", lesson)

    st.subheader("4. REPORT")

    report_prompt = f"""
    Act as a business analyst reporting to a CEO.
    Evidence: {json.dumps(results)}
    Write:
    1. Main finding
    2. Three business actions
    3. What evidence supports each conclusion
    4. What still needs verification
    Avoid inventing facts.
    """

    report = ask_llm(report_prompt)
    st.markdown(report)

# ---------------- APP ----------------

st.title("🕵️ AI Business Investigator")
st.write("Investigate a revenue drop, reflect, and learn for the next run.")

if st.button("Run Investigation"):
    try:
        run_agent()
    except requests.exceptions.ConnectionError:
        st.error("Ollama is not running. Open Ollama and try again.")
    except Exception as e:
        st.error(f"Something went wrong: {e}")

if st.button("Reset Agent Memory"):
    save_memory({"lesson": ""})
    st.success("Memory cleared. Next run starts fresh.")

st.subheader("Ask the investigator")
st.caption("Answers use the business data and saved agent lesson.")

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

for message in st.session_state.chat_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask about the business data or agent's saved lesson")
if question:
    st.session_state.chat_messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    try:
        with st.spinner("Thinking..."):
            answer = answer_question(question, st.session_state.chat_messages[:-1])
        st.session_state.chat_messages.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.markdown(answer)
    except requests.exceptions.ConnectionError:
        st.error("Ollama is not running. Open Ollama and try again.")
    except Exception as e:
        st.error(f"Something went wrong: {e}")
