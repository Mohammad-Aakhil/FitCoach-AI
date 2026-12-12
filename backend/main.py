"""FastAPI backend for FitCoach AI."""

from dotenv import load_dotenv
load_dotenv()

import json
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from calculator import full_calculate
from ai_client import chat, generate_meal_plan
from database import (
    init_db, update_user, get_user,
    save_calculation, get_calculations,
    save_chat_message, get_chat_history, clear_chat_history,
    save_meal_plan, get_meal_plans,
)

app = FastAPI(title="FitCoach AI", version="1.0.0")

DEFAULT_CORS_ORIGINS = ",".join(
    f"http://{host}:{port}"
    for host in ("localhost", "127.0.0.1")
    for port in (5500, 5501, 8080)
)
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", DEFAULT_CORS_ORIGINS).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB on startup
init_db()

DEFAULT_USER_ID = 1


# --- Request Models ---

class CalculateRequest(BaseModel):
    age: int
    gender: str
    weight_kg: float
    height_cm: float
    activity_level: float
    goal: str


class ChatRequest(BaseModel):
    message: str
    history: list[dict] = []


class MealPlanRequest(BaseModel):
    daily_calories: float
    goal: str
    protein_g: int
    carbs_g: int
    fat_g: int


# --- Endpoints ---

@app.post("/calculate")
def calculate(req: CalculateRequest):
    """Calculate BMI, TDEE, calories, and macros — saves to DB."""
    input_data = req.model_dump()
    result = full_calculate(**input_data)

    # Update user profile with latest inputs
    update_user(DEFAULT_USER_ID, age=req.age, gender=req.gender,
                weight_kg=req.weight_kg, height_cm=req.height_cm,
                activity_level=req.activity_level, goal=req.goal)

    # Save calculation to history
    save_calculation(DEFAULT_USER_ID, input_data, result)

    return result


@app.get("/calculations")
def get_calculation_history():
    """Get past calculation history."""
    return get_calculations(DEFAULT_USER_ID)


@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    """AI diet coach chat — saves messages to DB."""
    # Save user message
    save_chat_message(DEFAULT_USER_ID, "user", req.message)

    # Get AI reply
    reply = await chat(req.message, req.history)

    # Save AI reply
    save_chat_message(DEFAULT_USER_ID, "assistant", reply)

    return {"reply": reply}


@app.get("/chat/history")
def chat_history_endpoint():
    """Get saved chat history."""
    return get_chat_history(DEFAULT_USER_ID)


@app.delete("/chat/history")
def clear_chat_endpoint():
    """Clear chat history."""
    clear_chat_history(DEFAULT_USER_ID)
    return {"status": "cleared"}


@app.post("/meal-plan")
async def meal_plan_endpoint(req: MealPlanRequest):
    """Generate AI meal plan — saves to DB."""
    result = await generate_meal_plan(
        daily_calories=req.daily_calories,
        goal=req.goal,
        protein_g=req.protein_g,
        carbs_g=req.carbs_g,
        fat_g=req.fat_g,
    )

    if isinstance(result, list):
        # Save to DB
        save_meal_plan(DEFAULT_USER_ID, req.daily_calories, req.goal, json.dumps(result))
        return {"meal_plan": result}
    else:
        return {"meal_plan": [], "raw": result}


@app.get("/meal-plans")
def get_meal_plan_history():
    """Get past meal plans."""
    plans = get_meal_plans(DEFAULT_USER_ID)
    for p in plans:
        if p.get("plan_json"):
            p["plan_json"] = json.loads(p["plan_json"])
    return plans


@app.get("/user")
def get_user_profile():
    """Get current user profile."""
    return get_user(DEFAULT_USER_ID)


@app.get("/")
def root():
    return {"status": "ok", "app": "FitCoach AI", "version": "1.0.0"}
