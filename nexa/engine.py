
import re

from .storage import find_order, make_ticket
from .knowledge import retrieve_answer
from .rag import NEXARAG



class NEXAEngine:

    def __init__(self):
        self.api_key = None
        self.base_url = None
        self.model = None

        # Initialize NEXA RAG system
        self.rag = NEXARAG()
        self.rag.load_documents()

        print("NEXA RAG system initialized successfully!")

    def configure_llm(self, api_key=None, base_url=None, model=None):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model

    
    def handle(self, query):

        q = query.lower().strip()
        trace = []

        # AGENT 1: INTENT DETECTION

        return_words = [
            "return policy",
            "refund policy",
            "return window",
            "return period",
            "return rules",
            "refund rules",
            "send back",
            "send it back",
            "return an item",
            "return item",
            "take back",
            "exchange"
        ]

        complaint_words = [
            "damaged",
            "broken",
            "angry",
            "complaint",
            "wrong item",
            "not received",
            "fraud",
            "charged twice",
            "want a refund",
            "need a refund"
        ]

        order_words = [
            "order",
            "delivery",
            "tracking",
            "where is",
            "shipping",
            "shipment"
        ]

        account_words = [
            "password",
            "login",
            "account",
            "sign in",
            "forgot password"
        ]

        if any(word in q for word in return_words):
            intent = "return_policy"
            priority = "Normal"

        elif any(word in q for word in complaint_words):
            intent = "complaint"

            if any(word in q for word in [
                "damaged",
                "fraud",
                "charged twice",
                "angry"
            ]):
                priority = "High"
            else:
                priority = "Medium"

        elif any(word in q for word in order_words):
            intent = "order_status"
            priority = "Normal"

        elif any(word in q for word in account_words):
            intent = "account_help"
            priority = "Normal"

        else:
            intent = "faq"
            priority = "Normal"

        trace.append({
            "agent": "1 · Intent Agent",
            "detail": (
                f"Classified request as **{intent.replace('_', ' ')}** "
                f"· priority: {priority}."
            )
        })

        # ORDER LOOKUP

        if intent == "order_status":

            match = re.search(r"\bORD\d{4,}\b", query.upper())

            if match:
                order_id = match.group(0)
                order = find_order(order_id)

                if order:
                    reply = (
                        f"Your order **{order['order_id']}** is currently "
                        f"**{order['status']}**. "
                        f"Expected delivery: **{order['eta']}**. "
                        "This is sample demonstration data."
                    )

                    trace.append({
                        "agent": "2 · Knowledge Agent",
                        "detail": "Retrieved the matching sample order record."
                    })

                    trace.append({
                        "agent": "3 · Resolution Agent",
                        "detail": "Returned order status from the local database."
                    })

                    return self._maybe_llm(reply, query, trace)

                return self._escalate(
                    query,
                    priority,
                    "Order ID was not found in the sample database.",
                    trace
                )

            reply = (
                "Please share your order ID in the format "
                "**ORD1024** so I can check its status."
            )

            return self._maybe_llm(reply, query, trace)

        # COMPLAINT ESCALATION

        if intent == "complaint":

            reason = (
                "Complaint requires human review. "
                "NEXA will not promise or execute a refund."
            )

            return self._escalate(
                query,
                priority,
                reason,
                trace
            )

        # AGENT 2: CHROMADB SEMANTIC RETRIEVAL

        if intent == "account_help":
            search_query = "password reset login account support instructions"

        elif intent == "return_policy":
            search_query = "return refund eligibility return window policy"

        else:
            search_query = query

        try:
            results = self.rag.search(search_query, top_k=2)

        except Exception as exc:
            trace.append({
                "agent": "2 · Knowledge Agent",
                "detail": f"Knowledge search failed: {type(exc).__name__}."
            })

            return self._escalate(
                query,
                "Medium",
                "The knowledge retrieval system could not complete the search.",
                trace
            )

        # CHECK RETRIEVAL RESULTS

        if not results:
            trace.append({
                "agent": "2 · Knowledge Agent",
                "detail": "No knowledge document was retrieved."
            })

            return self._escalate(
                query,
                "Medium",
                "No relevant answer was found in the knowledge base.",
                trace
            )

        # USE THE BEST MATCH

        best_result = results[0]

        answer = best_result["content"]
        source = best_result["source"]

        # EXTRACT THE ANSWER FROM THE DOCUMENT

        if "Answer:" in answer:
            answer = answer.split("Answer:", 1)[1].strip()

        trace.append({
            "agent": "2 · Knowledge Agent",
            "detail": f"Retrieved information from **{source}** using ChromaDB semantic search."
        })

        # AGENT 3: RESOLUTION

        if intent == "account_help":
            resolution = (
                "Provided safe account self-service instructions. "
                "No password or verification code is requested."
            )

        else:
            resolution = (
                "Prepared an answer using the best matching "
                "knowledge-base document."
            )

        trace.append({
            "agent": "3 · Resolution Agent",
            "detail": resolution
        })

        return self._maybe_llm(answer, query, trace)

    def _maybe_llm(self, base_reply, query, trace):

        if not self.api_key or not self.model:
            return {
                "reply": base_reply,
                "trace": trace,
                "ticket": None
            }

        try:
            from openai import OpenAI

            client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )

            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are NEXA, a careful customer-support assistant. "
                            "Rewrite the supplied verified answer clearly and "
                            "empathetically. Do not invent facts, promise refunds, "
                            "or claim actions that have not occurred."
                        )
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Customer query: {query}\n"
                            f"Verified answer: {base_reply}"
                        )
                    }
                ],
                temperature=0.2
            )

            reply = response.choices[0].message.content or base_reply

            trace.append({
                "agent": "LLM Response Layer",
                "detail": "AI polished the verified support response."
            })

            return {
                "reply": reply,
                "trace": trace,
                "ticket": None
            }

        except Exception as exc:

            trace.append({
                "agent": "LLM fallback",
                "detail": (
                    f"API unavailable. Used local response instead. "
                    f"({type(exc).__name__})"
                )
            })

            return {
                "reply": base_reply,
                "trace": trace,
                "ticket": None
            }

    # HUMAN SUPPORT TICKET CREATION

    def _escalate(self, query, priority, reason, trace):

        ticket = make_ticket(query, priority, reason)

        trace.append({
            "agent": "4 · Escalation Agent",
            "detail": (
                f"Created **{ticket['ticket_id']}** "
                "and added it to the human support queue."
            )
        })

        reply = (
            "I'm sorry I couldn't safely resolve this automatically. "
            f"I've created support ticket **{ticket['ticket_id']}** "
            f"({priority} priority). A human support representative "
            "should review it. You won't need to repeat the issue; "
            "the ticket includes your message and a summary."
        )

        return {
            "reply": reply,
            "trace": trace,
            "ticket": ticket
        }
