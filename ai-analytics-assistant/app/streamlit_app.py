import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import streamlit as st
import ollama
from pipeline import ask, MODEL, VERSION
from charts import choose_chart, build_figure, summarize, _fmt
from llm import explain_sql
from validator import ROLES

APP_TITLE = "Ask Your Data"
APP_TAGLINE = ("A plain-English SQL assistant. Ask a question about the shop's orders, "
               "and it writes the query, checks that it is safe, and shows you the answer.")

st.set_page_config(page_title=APP_TITLE, layout="centered")
st.markdown("""
<style>
h1, h2, h3 { font-weight: 700; letter-spacing: -0.01em; }
.stApp { border-top: 6px solid #C74634; }
.block-container { padding-top: 2.5rem; max-width: 820px; }
div.stButton > button { border-radius: 4px; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

ROLE_INFO = {
    "admin": "Sees every table and column. Read-only, like everyone else.",
    "analyst": "No payments table, and zip-code columns are hidden.",
    "viewer": "Only orders, order items, products and reviews.",
}
EXAMPLES = [
    "What are the top 5 product categories by revenue?",
    "How many orders are there for each order status?",
    "What was the total revenue for each month of 2017?",
    "How many unique customers are there?",
    "What is the average review score?",
]

def friendly_block(reason):
    if any(k in reason for k in ("only SELECT", "write or admin", "exactly one")):
        return ("This assistant is read-only. It can look things up and summarize them, "
                "but it can't create, change or delete anything.")
    if "table not allowed" in reason:
        return "Your role doesn't have access to the table that question needs."
    if "column not allowed" in reason or "SELECT *" in reason:
        return "That question needs a column your role isn't allowed to see."
    if "table functions" in reason or "schema-qualified" in reason or "function not allowed" in reason:
        return "That query reaches outside the shop's data, which isn't allowed."
    return "The safety layer didn't allow that query."

def set_question(text):
    st.session_state["q"] = text

with st.sidebar:
    st.header("Settings")
    role = st.selectbox("Your role", list(ROLES.keys()), index=1)
    st.caption(ROLE_INFO[role])
    st.caption(f"Model: {MODEL} (prompt {VERSION}), running on this computer.")
    st.subheader("Try an example")
    for ex in EXAMPLES:
        st.button(ex, on_click=set_question, args=(ex,))
    st.divider()
    if st.button("Free memory (unload model)"):
        try:
            ollama.generate(model=MODEL, prompt="", keep_alive=0)
            st.success("Model unloaded. It reloads on the next question.")
        except Exception as e:
            st.error(f"Could not unload: {str(e)[:100]}")

st.title(APP_TITLE)
st.markdown(f"<p style='font-size:1.08rem; color:#6B6258;'>{APP_TAGLINE}</p>", unsafe_allow_html=True)

question = st.text_input("Your question", key="q",
                         placeholder="e.g. Which month had the highest revenue?")
if st.button("Ask", type="primary") and question.strip():
    with st.spinner("Writing the query..."):
        st.session_state["last"] = ask(question.strip(), role)
        st.session_state.pop("explanation", None)

r = st.session_state.get("last")
if r:
    st.write("")
    if r["status"] == "ok":
        df = r["data"]
        kind = choose_chart(df)
        with st.container(border=True):
            st.markdown(f"**{summarize(df, kind)}**")
            st.caption(f"{r['message']} \u00b7 {r['seconds']} s \u00b7 role: {r['role']}")
            if kind == "metric":
                st.metric(label=str(df.columns[0]), value=_fmt(df.iloc[0, 0]))
            elif kind in ("bar", "line"):
                st.plotly_chart(build_figure(df, kind), width="stretch")
            st.dataframe(df, width="stretch")
            if len(df) >= 1000:
                st.caption("Showing the first 1,000 rows only.")
        with st.expander("See the SQL"):
            st.code(r["sql"], language="sql")
            if st.button("Explain this SQL in plain words"):
                with st.spinner("Explaining..."):
                    st.session_state["explanation"] = explain_sql(r["sql"], MODEL)
            if "explanation" in st.session_state:
                st.write(st.session_state["explanation"])
                st.caption("Written by the model, so check it against the SQL.")
    elif r["status"] == "blocked":
        st.warning(friendly_block(r["message"]))
        st.caption(f"Reason from the safety layer: {r['message']}")
        with st.expander("Query the model wrote"):
            st.code(r["sql"], language="sql")
    else:
        st.error("I couldn't turn that into a working query. Try rephrasing it, or ask about "
                 "orders, products, customers, sellers, payments or reviews.")
        with st.expander("Technical details"):
            st.write(r["message"])
            st.code(r["sql"] or "(no SQL produced)", language="sql")