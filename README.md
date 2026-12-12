# FitCoach AI – Fitness & Diet Coach

[![CI](https://github.com/Mohammad-Aakhil/FitCoach-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/Mohammad-Aakhil/FitCoach-AI/actions/workflows/ci.yml)

FitCoach AI is a small web app that works out your daily calorie and macro targets and gives you an AI diet coach to chat with. I built it as my MCA project.

<p>
  <img src="docs/screenshots/01-home.png" width="30%" alt="Home page">
  <img src="docs/screenshots/03-calculator-results.png" width="30%" alt="Calculator results">
  <img src="docs/screenshots/07-plan-mealplan-generated.png" width="30%" alt="Generated meal plan">
</p>

## Features

- **Calculator:** BMI with its category, BMR (Mifflin-St Jeor), TDEE from your activity level, and daily calories adjusted for your goal (cut, maintain or bulk).
- **Macros:** daily protein, carbs and fat targets in grams, based on your goal.
- **AI chat:** ask the diet coach questions about food, nutrition and meal ideas. The chat history is saved.
- **Meal plan:** generate a one-day meal plan (breakfast, lunch, dinner and snacks) that matches your calorie and macro targets.

## Tech stack

| Layer    | Tech |
|----------|------|
| Backend  | Python, FastAPI, Uvicorn, Pydantic |
| AI       | [OpenRouter](https://openrouter.ai) chat completions over `httpx` (default model: Llama 3.3 70B Instruct, free tier) |
| Database | SQLite through Python's built-in `sqlite3` (`backend/fitcoach.db`, created on first run) |
| Frontend | 4 static HTML pages with Tailwind (CDN) and plain JavaScript |

## Project structure

```
backend/
  main.py          FastAPI app and routes
  calculator.py    BMI / BMR / TDEE / macro maths
  ai_client.py     OpenRouter client (chat and meal plan)
  database.py      SQLite helpers
  requirements.txt
  .env.example     copy this to .env
frontend/
  index.html  calculator.html  chat.html  plan.html
docs/screenshots/
```

## Setup

You need Python 3.11+ and a free [OpenRouter API key](https://openrouter.ai/keys).

```bash
# 1. Configure the environment
cp backend/.env.example backend/.env
# then edit backend/.env and set OPENROUTER_API_KEY

# 2. Create a virtual environment and install
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt

# 3. Run the API (on http://127.0.0.1:8000)
cd backend
uvicorn main:app --reload
```

To serve the frontend, open a second terminal:

```bash
cd frontend
python -m http.server 5500
```

Then open http://127.0.0.1:5500/index.html. The VS Code "Live Server" extension on port 5500 works too.

> The API only accepts browser requests from the origins in `CORS_ORIGINS` (see below). If you open the HTML files straight from disk (`file://`), add `null` to `CORS_ORIGINS`.

### API endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET    | `/` | Health check |
| POST   | `/calculate` | BMI, BMR, TDEE, calories and macros |
| GET    | `/calculations` | Past calculations |
| POST   | `/chat` | Ask the AI coach |
| GET / DELETE | `/chat/history` | Read or clear the chat history |
| POST   | `/meal-plan` | Generate a one-day meal plan |
| GET    | `/meal-plans` | Past meal plans |
| GET    | `/user` | Saved user profile |

Interactive docs are at http://127.0.0.1:8000/docs when the server is running.

## Environment variables

Set these in `backend/.env`. Never commit that file.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENROUTER_API_KEY` | Yes | none | Your OpenRouter API key. Chat and meal plans fail without it. |
| `OPENROUTER_MODEL` | No | `meta-llama/llama-3.3-70b-instruct:free` | Any OpenRouter model id |
| `CORS_ORIGINS` | No | `localhost` and `127.0.0.1` on ports 5500, 5501 and 8080 | Comma-separated list of frontend origins allowed to call the API |

## Current limitations

The app is a working prototype. These gaps are known:

- **Single user, no login.** Every request uses one hard-coded user, so all data is shared.
- **No progress tracking.** Past calculations are saved, but there are no charts and no weight log over time.
- **No automated tests yet.**
- **The API URL is hard-coded** to `http://127.0.0.1:8000` in each HTML page, so the frontend only works against a local backend.
- The meal plan covers a single day only, and the AI output is not checked by a nutritionist. This app is not medical advice.
