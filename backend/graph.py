from typing import TypedDict, Optional

from langgraph.graph import StateGraph, END

from llm import llm


class TravelState(TypedDict, total=False):
    question: str
    route: str
    document_context: str
    answer: str


# -----------------------------------------
# ROUTER
# -----------------------------------------

def route_question(state: TravelState):

    question = state["question"]

    prompt = f"""
You are a travel assistant router.

Classify the user's question into exactly ONE category:

GENERAL
DOCUMENT
HYBRID

GENERAL:
Questions about travel, countries, destinations,
weather, attractions, food, hotels, visas,
transportation, trip planning, etc.

DOCUMENT:
Questions that specifically require information
from an uploaded travel document, flight ticket,
hotel booking, itinerary PDF, etc.

HYBRID:
Questions that require BOTH:
1. information from the uploaded document
2. general travel knowledge

User question:
{question}

Return ONLY one word:
GENERAL
DOCUMENT
HYBRID
"""

    response = llm.invoke(prompt)

    route = response.content.strip().upper()

    if route not in ["GENERAL", "DOCUMENT", "HYBRID"]:
        route = "GENERAL"

    return {
        "route": route
    }


# -----------------------------------------
# GENERAL LLM
# -----------------------------------------

def general_answer(state: TravelState):

    question = state["question"]

    prompt = f"""
You are Bonvoyage, an intelligent travel planning assistant.

Answer the user's travel question clearly and helpfully.

User:
{question}

Give practical information.
If the user asks about a country, destination,
city, attraction, food, transportation or itinerary,
provide useful details.

Do not assume the user is asking about Japan.
The user may ask about ANY country in the world.
"""

    response = llm.invoke(prompt)

    return {
        "answer": response.content
    }


# -----------------------------------------
# DOCUMENT ANSWER
# -----------------------------------------

def document_answer(state: TravelState):

    question = state["question"]
    context = state.get("document_context", "")

    prompt = f"""
You are Bonvoyage, a travel document assistant.

Answer the user's question using the uploaded
travel document information below.

DOCUMENT:
{context}

USER QUESTION:
{question}

Rules:
- Use the document information.
- Do not invent flight numbers, dates, times,
  airports or booking information.
- If the answer is not present in the document,
  clearly say that it is not available.
"""

    response = llm.invoke(prompt)

    return {
        "answer": response.content
    }


# -----------------------------------------
# HYBRID ANSWER
# -----------------------------------------

def hybrid_answer(state: TravelState):

    question = state["question"]
    context = state.get("document_context", "")

    prompt = f"""
You are Bonvoyage, an intelligent travel assistant.

You need to answer using BOTH:
1. The user's uploaded travel document
2. General travel knowledge

DOCUMENT INFORMATION:
{context}

USER QUESTION:
{question}

Give a useful answer.

Clearly distinguish between:
- information found in the user's document
- general travel information

Never invent information about the user's booking.
"""

    response = llm.invoke(prompt)

    return {
        "answer": response.content
    }


# -----------------------------------------
# ROUTING LOGIC
# -----------------------------------------

def choose_route(state: TravelState):

    route = state["route"]

    if route == "GENERAL":
        return "general"

    if route == "DOCUMENT":
        return "document"

    return "hybrid"


# -----------------------------------------
# LANGGRAPH
# -----------------------------------------

graph_builder = StateGraph(TravelState)

graph_builder.add_node("router", route_question)
graph_builder.add_node("general", general_answer)
graph_builder.add_node("document", document_answer)
graph_builder.add_node("hybrid", hybrid_answer)

graph_builder.set_entry_point("router")

graph_builder.add_conditional_edges(
    "router",
    choose_route,
    {
        "general": "general",
        "document": "document",
        "hybrid": "hybrid"
    }
)

graph_builder.add_edge("general", END)
graph_builder.add_edge("document", END)
graph_builder.add_edge("hybrid", END)

travel_graph = graph_builder.compile()
