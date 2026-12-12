"""OpenRouter API client for AI chat and meal plan generation."""

import os
import json
import httpx

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.3-70b-instruct:free")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """You are FitCoach AI, a friendly and knowledgeable diet and nutrition coach.
You help users with:
- Meal planning and food suggestions
- Nutrition advice and calorie information
- Healthy eating habits and diet tips
- Exercise and diet balance

Keep responses concise (2-4 paragraphs max). Be encouraging and practical.
If asked about medical conditions, remind users to consult a doctor."""

MEAL_PLAN_PROMPT = """You are a nutrition expert. Generate a simple daily meal plan as a JSON array.
Each item must have exactly these keys: "meal", "food_items", "calories"
- "meal": one of "Breakfast", "Lunch", "Dinner", "Snacks"
- "food_items": brief description of foods (1-2 sentences)
- "calories": approximate calorie count as a string like "450"

Return ONLY a valid JSON array, no other text. Example:
[{"meal":"Breakfast","food_items":"Oatmeal with banana and honey","calories":"350"}]"""


async def chat(message: str, history: list[dict] = None) -> str:
    """Send a chat message to OpenRouter and return the AI reply."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if history:
        # Include last 10 messages for context
        for msg in history[-10:]:
            messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": message})

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={"model": OPENROUTER_MODEL, "messages": messages},
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


async def generate_meal_plan(daily_calories: float, goal: str,
                              protein_g: int, carbs_g: int, fat_g: int) -> list[dict]:
    """Generate an AI meal plan and return structured data."""
    user_msg = (
        f"Create a daily meal plan for someone with these targets:\n"
        f"- Daily calories: {daily_calories} kcal\n"
        f"- Goal: {goal}\n"
        f"- Protein: {protein_g}g, Carbs: {carbs_g}g, Fat: {fat_g}g\n\n"
        f"Return ONLY a JSON array with 4 meals (Breakfast, Lunch, Dinner, Snacks)."
    )

    messages = [
        {"role": "system", "content": MEAL_PLAN_PROMPT},
        {"role": "user", "content": user_msg},
    ]

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={"model": OPENROUTER_MODEL, "messages": messages},
        )
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"]

    # Try to parse JSON from the response
    try:
        # Strip markdown code fences if present
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]
            cleaned = cleaned.rsplit("```", 1)[0]
        return json.loads(cleaned)
    except (json.JSONDecodeError, IndexError):
        # Return raw text as fallback
        return raw
