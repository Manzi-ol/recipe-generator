# Recipe Generator

> Project #51 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

Tell it what is in your kitchen and what you cannot eat. It ranks recipes from a
built-in dataset of 11 dishes by how much of each recipe you can already cover,
then shows the missing ingredients and the steps.

It works fully offline. If `OPENAI_API_KEY` is set, an optional OpenAI-compatible
model can suggest a recipe when nothing in the dataset fits.

## Features

- 11 built-in recipes with tags, times, ingredients and steps
- Match score based on ingredient coverage
- Filters: vegetarian, vegan, gluten-free, dairy-free, max time
- Shows missing ingredients and what to shop for
- Optional LLM suggestion (never required, never called by tests)
- JSON API plus a small web UI

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## API

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/api/recipes` | List the recipe dataset |
| `POST` | `/api/match` | Match `{ingredients: [], constraints: [], max_time: 30}` |

```bash
curl -X POST http://127.0.0.1:5000/api/match ^
  -H "Content-Type: application/json" ^
  -d "{\"ingredients\": [\"pasta\", \"tomato\", \"garlic\"], \"constraints\": [\"vegan\"]}"
```

## Optional AI

Set `OPENAI_API_KEY` (and optionally `OPENAI_BASE_URL` / `OPENAI_MODEL`) to enable
`use_ai: true` requests. Without a key the API still returns deterministic matches
and reports `ai_available: false`.

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `recipe_engine.py` | Dataset, matching, optional LLM call |
| `app.py` | Flask routes |
| `templates/index.html` | Web UI |
| `test_app.py` | Tests |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 3: AI-Powered.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/recipe-generator)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t recipe-generator .
docker run -p 8000:8000 -e PORT=8000 recipe-generator
```
