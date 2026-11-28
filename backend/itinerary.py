import json
import re
from datetime import date

from llm import llm


def _build_prompt(destination, start_date, end_date, number_of_days, travelers, budget, interests_list):
    interests_text = ", ".join(interests_list) if interests_list else "general sightseeing"

    return f"""You are a professional travel planner. Create a detailed, day-by-day itinerary.

Destination: {destination}
Start date: {start_date}
End date: {end_date}
Number of days: {number_of_days}
Number of travelers: {travelers}
Budget: {budget if budget else "not specified"}
Interests: {interests_text}

Requirements:
- Each day MUST have genuinely different activities, places, and neighborhoods — do not repeat the same activity text across days.
- Reflect the destination's real attractions, food, and culture as specifically as possible.
- Make the plan progress logically (e.g. arrival/orientation on day 1, day trips or deep-dive areas in the middle, relaxed wind-down/departure prep on the last day).
- Tailor activities to the stated interests where relevant.
- 3 to 5 activities per day.

Respond with ONLY valid JSON (no markdown fences, no commentary), matching exactly this schema:

{{
  "days": [
    {{
      "day": 1,
      "title": "Day 1: <short theme, e.g. Arrival and Old Town>",
      "activities": ["...", "...", "..."]
    }}
  ]
}}

The "days" array must contain exactly {number_of_days} entries, numbered 1 through {number_of_days}."""


def _extract_json(text):
    """DeepSeek sometimes wraps JSON in ```json fences despite instructions; strip if present."""
    text = text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fence_match:
        return fence_match.group(1)
    return text


def _fallback_days(destination, number_of_days, interests_list):
    """Used only if the LLM call fails or returns unparsable output, so the app never crashes."""
    days = []
    for day_number in range(1, number_of_days + 1):
        if day_number == 1:
            activities = [
                f"Arrive and get oriented in {destination}",
                "Visit a top landmark near your accommodation",
                "Try a well-known local dish for dinner",
            ]
        elif day_number == number_of_days:
            activities = [
                "Relaxed morning, revisit a favorite spot",
                "Last-minute souvenir shopping",
                "Head to the airport / departure",
            ]
        else:
            activities = [
                f"Explore a different neighborhood of {destination} (day {day_number})",
                "Visit a museum, market, or cultural site",
                "Try a different local restaurant",
            ]
        if interests_list:
            activities.append("Interest focus: " + ", ".join(interests_list))
        days.append({"day": day_number, "title": f"Day {day_number}", "activities": activities})
    return days


def generate_itinerary(
    destination,
    start_date,
    end_date,
    travelers=1,
    budget="",
    interests=""
):
    """
    Generate a personalized, LLM-generated day-by-day itinerary.
    """

    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
        number_of_days = (end - start).days + 1
    except Exception:
        number_of_days = 3

    number_of_days = max(1, min(number_of_days, 14))

    interests_list = []
    if interests:
        interests_list = [item.strip() for item in interests.split(",") if item.strip()]

    prompt = _build_prompt(
        destination, start_date, end_date, number_of_days, travelers, budget, interests_list
    )

    try:
        response = llm.invoke(prompt)
        raw_text = response.content if hasattr(response, "content") else str(response)
        parsed = json.loads(_extract_json(raw_text))
        days = parsed["days"]

        # sanity check: correct count and shape
        if not isinstance(days, list) or len(days) != number_of_days:
            raise ValueError("LLM returned unexpected number of days")

    except Exception:
        days = _fallback_days(destination, number_of_days, interests_list)

    return {
        "destination": destination,
        "start_date": start_date,
        "end_date": end_date,
        "travelers": travelers,
        "budget": budget,
        "interests": interests_list,
        "days": days,
    }