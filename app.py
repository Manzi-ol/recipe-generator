"""Flask web app for the recipe generator.

Project #51 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import os

from flask import Flask, jsonify, render_template, request

from recipe_engine import CONSTRAINTS, RECIPES, find_recipes, llm_suggest

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html", recipes=RECIPES, constraints=CONSTRAINTS)


@app.get("/api/recipes")
def list_recipes():
    return jsonify(
        {
            "count": len(RECIPES),
            "recipes": [
                {
                    "id": r["id"],
                    "name": r["name"],
                    "time_min": r["time_min"],
                    "tags": r["tags"],
                }
                for r in RECIPES
            ],
        }
    )


@app.post("/api/match")
def match():
    data = request.get_json(silent=True) or {}
    ingredients = data.get("ingredients") or []
    if isinstance(ingredients, str):
        ingredients = [part for part in ingredients.replace("\n", ",").split(",")]
    ingredients = [str(item).strip() for item in ingredients if str(item).strip()]
    if not ingredients:
        return jsonify({"error": "Provide at least one ingredient."}), 400

    constraints = data.get("constraints") or []
    if isinstance(constraints, str):
        constraints = [part for part in constraints.split(",")]
    constraints = [str(item).strip() for item in constraints if str(item).strip()]

    max_time = data.get("max_time")
    if max_time in ("", None):
        max_time = None
    else:
        try:
            max_time = int(max_time)
        except (TypeError, ValueError):
            return jsonify({"error": "max_time must be a number of minutes."}), 400
        if max_time < 5:
            return jsonify({"error": "max_time must be at least 5 minutes."}), 400

    try:
        matches = find_recipes(ingredients, constraints, max_time, data.get("limit", 5))
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    suggestion = None
    if data.get("use_ai") and not matches:
        suggestion = llm_suggest(ingredients, constraints, max_time)

    return jsonify(
        {
            "count": len(matches),
            "matches": matches,
            "ai_suggestion": suggestion,
            "ai_available": bool(os.environ.get("OPENAI_API_KEY")),
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", "5000")))