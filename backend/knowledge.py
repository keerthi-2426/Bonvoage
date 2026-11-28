import json
import re

from llm import llm


def _extract_json(text):
    """Strip markdown code fences if the model wraps JSON in them."""
    text = text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fence_match:
        return fence_match.group(1)
    return text


def answer_general_question(question: str) -> str:
    """
    Answer general travel questions using DeepSeek.
    """

    prompt = f"""
You are Bonvoyage, an intelligent AI travel assistant.

Answer the user's travel question clearly and helpfully.

User question:
{question}

Important:
- The user can ask about ANY country or destination.
- Do not assume Japan.
- Give practical travel information.
- If information may change frequently, tell the user to verify
  current details before making bookings.
"""

    response = llm.invoke(prompt)

    return response.content


def _fallback_destination_info(destination: str) -> dict:
    """Used only if the LLM call or JSON parsing fails, so the API never breaks the frontend."""
    return {
        "destination": destination,
        "currency": "Not available",
        "best_time": "Not available",
        "highlights": [],
        "food": [],
        "transportation": "Not available",
        "travel_tips": []
    }


def explore_destination(destination: str) -> dict:
    """
    Generate structured, useful information about a destination,
    in the exact shape the frontend expects.
    """

    prompt = f"""You are Bonvoyage, a travel information assistant.

Provide useful information about this destination: {destination}

The destination can be ANY country or city in the world. Do not assume Japan.

Respond with ONLY valid JSON (no markdown fences, no commentary), matching exactly this schema:

{{
  "destination": "{destination}",
  "currency": "<currency name and symbol used there>",
  "best_time": "<short phrase, e.g. 'October to March'>",
  "highlights": ["<place 1>", "<place 2>", "<place 3>", "<place 4>", "<place 5>"],
  "food": ["<dish 1>", "<dish 2>", "<dish 3>", "<dish 4>", "<dish 5>"],
  "transportation": "<short summary of getting around>",
  "travel_tips": ["<tip 1>", "<tip 2>", "<tip 3>"]
}}"""

    try:
        response = llm.invoke(prompt)
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed = json.loads(_extract_json(raw_text))

        # sanity check required fields exist and are the right type
        parsed["destination"] = parsed.get("destination") or destination
        parsed["currency"] = parsed.get("currency") or "Not available"
        parsed["best_time"] = parsed.get("best_time") or "Not available"
        parsed["highlights"] = parsed.get("highlights") if isinstance(parsed.get("highlights"), list) else []
        parsed["food"] = parsed.get("food") if isinstance(parsed.get("food"), list) else []
        parsed["transportation"] = parsed.get("transportation") or "Not available"
        parsed["travel_tips"] = parsed.get("travel_tips") if isinstance(parsed.get("travel_tips"), list) else []

        return parsed

    except Exception:
        return _fallback_destination_info(destination)


def search_destinations(query: str) -> list:
    """
    Search/recommend destinations based on a user's query.
    """

    prompt = f"""
You are Bonvoyage, a travel recommendation assistant.

The user is searching for:
{query}

Suggest 5 suitable destinations.

Return ONLY a simple list of destination names,
one per line.
"""

    response = llm.invoke(prompt)

    destinations = []

    for line in response.content.splitlines():

        line = line.strip()

        if not line:
            continue

        # Remove numbering such as "1. Paris"
        if "." in line[:4]:
            line = line.split(".", 1)[1].strip()

        destinations.append(line)

    return destinations[:5]