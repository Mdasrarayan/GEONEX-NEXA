
import streamlit as st
from nexa.engine import NEXAEngine
from nexa.storage import load_tickets, save_ticket, load_orders, get_metrics

st.set_page_config(page_title="NEXA | GEONEX", page_icon="🤖", layout="wide")
st.markdown("""
<style>
.stApp {background: linear-gradient(135deg,#100b1d 0%,#171027 55%,#21123a 100%); color:#f6f1ff;}
section[data-testid="stSidebar"] {background:#160f25; border-right:1px solid #392653;}
div[data-testid="stMetric"] {background:#211632; padding:16px; border:1px solid #493261; border-radius:14px;}
.chat-bubble {padding:14px 16px; border-radius:14px; margin:8px 0; background:#241a35; border:1px solid #493261;}
.small-muted {color:#b9a9ce; font-size:0.85rem;}
h1,h2,h3 {color:#f7f0ff;}
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state: st.session_state.messages=[]
if "engine" not in st.session_state: st.session_state.engine=NEXAEngine()
if "last_trace" not in st.session_state: st.session_state.last_trace=[]
if "tickets_cache" not in st.session_state: st.session_state.tickets_cache=load_tickets()

with st.sidebar:
    st.markdown("# 🟣 NEXA")
    st.caption("Next-Generation Intelligent Customer Support")
    st.markdown("**GEONEX · Spectrum 1.0**")
    st.divider()
    mode=st.radio("Response engine",["Demo mode (no API key)","OpenAI-compatible API"],index=0)
    api_key=""
    base_url=""
    model=""
    if mode=="OpenAI-compatible API":
        api_key=st.text_input("API key",type="password",help="Use a provider API key. It is held only in this Streamlit session.")
        base_url=st.text_input("Base URL (optional)",placeholder="https://api.openai.com/v1")
        model=st.text_input("Model name",placeholder="Enter a model supported by your provider")
        st.caption("Never commit API keys to GitHub.")
    st.divider()
    st.markdown("**Try these demo queries**")
    examples=[
        "What is your return policy?",
        "Where is my order ORD1024?",
        "My package arrived damaged and I want a refund.",
        "I forgot my password. How can I reset it?"
    ]
    for q in examples:
        if st.button(q,use_container_width=True):
            st.session_state.pending_query=q
    if st.button("Clear conversation",use_container_width=True):
        st.session_state.messages=[]
        st.session_state.last_trace=[]
        st.rerun()

st.title("NEXA — Intelligent Customer Support")
st.caption("An agentic support prototype: understand → retrieve → resolve → escalate")
chat_tab, tickets_tab, analytics_tab, about_tab=st.tabs(["💬 Customer Chat","🎫 Support Tickets","📊 Analytics","ℹ️ About"])

with chat_tab:
    left,right=st.columns([2.1,1])
    with left:
        st.subheader("Customer conversation")
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"],avatar="🧑" if msg["role"]=="user" else "🤖"):
                st.markdown(msg["content"])
        query=st.chat_input("Describe your issue or ask a question…")
        if "pending_query" in st.session_state:
            query=st.session_state.pop("pending_query")
        if query:
            st.session_state.messages.append({"role":"user","content":query})
            with st.spinner("NEXA is coordinating its agents…"):
                engine=st.session_state.engine
                if mode=="OpenAI-compatible API" and api_key and model:
                    engine.configure_llm(api_key=api_key,base_url=base_url or None,model=model)
                else:
                    engine.configure_llm(api_key=None,base_url=None,model=None)
                result=engine.handle(query)
            st.session_state.messages.append({"role":"assistant","content":result["reply"]})
            st.session_state.last_trace=result["trace"]
            if result.get("ticket"):
                save_ticket(result["ticket"])
                st.session_state.tickets_cache=load_tickets()
            st.rerun()
    with right:
        st.subheader("Agent activity")
        if st.session_state.last_trace:
            for item in st.session_state.last_trace:
                st.markdown(f"**{item['agent']}**")
                st.caption(item["detail"])
                st.divider()
        else:
            st.info("Agent activity will appear here after a customer sends a message.")
        st.caption("Demo mode uses deterministic sample data. API mode uses the configured language model for response drafting; safety routing remains in the application.")

with tickets_tab:
    st.subheader("Human support queue")
    tickets=load_tickets()
    if not tickets:
        st.info("No escalated tickets yet. Try the damaged-product demo query.")
    else:
        for t in reversed(tickets):
            with st.expander(f"{t['ticket_id']} · {t['priority']} · {t['status']}"):
                st.write("**Customer issue:**",t["issue"])
                st.write("**Summary:**",t["summary"])
                st.write("**Reason:**",t["reason"])
                st.write("**Created:**",t["created_at"])
                st.write("**Assigned to:**",t["assigned_to"])

with analytics_tab:
    st.subheader("Prototype metrics")
    metrics=get_metrics()
    a,b,c,d=st.columns(4)
    a.metric("Total tickets",metrics["total_tickets"])
    b.metric("Open tickets",metrics["open_tickets"])
    c.metric("High priority",metrics["high_priority"])
    d.metric("Sample orders",len(load_orders()))
    st.caption("Metrics are based on local prototype data. Do not present these as real production performance results.")

with about_tab:
    st.subheader("About this prototype")
    st.markdown("""
**NEXA** is a GEONEX prototype for Spectrum 1.0 under *Smart Automation & Agentic AI*.

**Core workflow**
1. Intent Agent classifies the customer's request and urgency.
2. Knowledge Agent retrieves relevant approved support information.
3. Resolution Agent handles safe, simulated tasks such as checking sample order status.
4. Escalation Agent creates a support ticket when a case is sensitive, unresolved or needs a human decision.

**Prototype limitations**
- Uses fictional sample customers and orders.
- No real payment, refund, shipping or account system is connected.
- Human escalation is represented by a local ticket queue.
- For production, add authentication, access controls, audit logs, secure integrations and human approval for sensitive actions.
""")
    st.markdown("**Team GEONEX** · Praven Mustare (Leader) · Adarsh · Roshan · Mohammed Asrar Ayan")
    st.markdown("Guru Nanak Dev Engineering College, Bidar · Spectrum 1.0")
