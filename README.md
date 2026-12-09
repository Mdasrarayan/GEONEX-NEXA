
# NEXA — GEONEX Customer Support Prototype

A Streamlit prototype for Spectrum 1.0: Smart Automation & Agentic AI.

## 1. Requirements
- Python 3.10 or newer
- Internet connection only if you choose an external LLM API
- An API key is optional; demo mode works without one

## 2. Run on Windows
Open Command Prompt in this folder:

```bash
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will open the app in your browser. If it does not, open the local URL shown in the terminal (usually http://localhost:8501).

## 3. First demo (no API key)
Keep **Demo mode (no API key)** selected.

Try:
- `What is your return policy?`
- `Where is my order ORD1024?`
- `I forgot my password. How can I reset it?`
- `My package arrived damaged and I want a refund.`

The last example should create a ticket. Open the **Support Tickets** tab to see it.

## 4. Optional LLM API mode
Choose **OpenAI-compatible API** in the sidebar and enter:
- API key
- Provider base URL (if required by your provider)
- Exact model name supported by that provider

This mode uses the OpenAI Python SDK's compatible chat-completions interface to polish a verified local answer. If the API call fails, NEXA falls back to the local answer. Do not paste API keys into source code or commit them to Git.

## 5. Project structure
```text
GEONEX_NEXA/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── nexa/
│   ├── __init__.py
│   ├── engine.py
│   ├── knowledge.py
│   └── storage.py
├── knowledge_base/
│   ├── account_support.txt
│   ├── delivery_policy.txt
│   ├── product_support.txt
│   └── refund_policy.txt
└── data/
    ├── orders.json
    └── tickets.json
```

## 6. What is real and what is simulated?
- Real: Streamlit interface, local document retrieval, local order lookup, ticket persistence, routing logic.
- Simulated: store, customers, orders, human support queue.
- Optional: external LLM response polishing.
- Not implemented: real refund processing, real courier APIs, real authentication, production-grade agent autonomy.

## 7. 24-hour enhancement roadmap
1. Make the baseline chatbot and ticket flow run first.
2. Add a better retrieval layer (embeddings + Chroma/FAISS) if time permits.
3. Add confidence thresholds and explicit source citations.
4. Add ticket status updates and admin resolution controls.
5. Add a test script with normal, unknown, urgent and adversarial queries.
6. Rehearse a 3-minute demo and explain limitations honestly.
