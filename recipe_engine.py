"""Recipe matching engine.

Project #51 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import json
import os
import urllib.request

CONSTRAINTS = ["vegetarian", "vegan", "gluten-free", "dairy-free"]

RECIPES = [
    {
        "id": "tomato-pasta",
        "name": "Tomato Garlic Pasta",
        "time_min": 20,
        "servings": 2,
        "tags": ["vegetarian", "vegan", "dairy-free"],
        "ingredients": ["pasta", "tomato", "garlic", "olive oil", "basil"],
        "steps": [
            "Boil the pasta in salted water until al dente.",
            "Soften garlic in olive oil, then add chopped tomato.",
            "Simmer 8 minutes, season, and toss with pasta and basil.",
        ],
    },
    {
        "id": "veggie-omelette",
        "name": "Veggie Omelette",
        "time_min": 15,
        "servings": 1,
        "tags": ["vegetarian", "gluten-free"],
        "ingredients": ["eggs", "onion", "tomato", "cheese", "butter"],
        "steps": [
            "Beat the eggs with salt and pepper.",
            "Cook onion and tomato in butter for 3 minutes.",
            "Pour in eggs, add cheese, and fold when just set.",
        ],
    },
    {
        "id": "chicken-rice-bowl",
        "name": "Chicken Rice Bowl",
        "time_min": 35,
        "servings": 2,
        "tags": ["dairy-free"],
        "ingredients": ["chicken", "rice", "onion", "garlic", "soy sauce"],
        "steps": [
            "Cook the rice.",
            "Sear diced chicken with onion and garlic.",
            "Finish with soy sauce and serve over rice.",
        ],
    },
    {
        "id": "lentil-soup",
        "name": "Lentil Soup",
        "time_min": 40,
        "servings": 4,
        "tags": ["vegetarian", "vegan", "gluten-free", "dairy-free"],
        "ingredients": ["lentils", "onion", "carrot", "garlic", "cumin"],
        "steps": [
            "Soften onion, carrot and garlic.",
            "Add lentils, cumin and 1 litre of water.",
            "Simmer 30 minutes until the lentils are soft.",
        ],
    },
    {
        "id": "bean-tacos",
        "name": "Bean Tacos",
        "time_min": 15,
        "servings": 2,
        "tags": ["vegetarian", "vegan", "dairy-free"],
        "ingredients": ["beans", "tortilla", "onion", "tomato", "cumin"],
        "steps": [
            "Fry onion with cumin.",
            "Add beans and tomato and mash lightly.",
            "Warm tortillas and fill.",
        ],
    },
    {
        "id": "banana-oat-pancakes",
        "name": "Banana Oat Pancakes",
        "time_min": 20,
        "servings": 2,
        "tags": ["vegetarian"],
        "ingredients": ["banana", "oats", "eggs", "milk"],
        "steps": [
            "Blend banana, oats, eggs and milk.",
            "Rest the batter for 5 minutes.",
            "Cook small pancakes on a non-stick pan.",
        ],
    },
    {
        "id": "peanut-noodles",
        "name": "Peanut Noodles",
        "time_min": 15,
        "servings": 2,
        "tags": ["vegetarian", "vegan", "dairy-free"],
        "ingredients": ["noodles", "peanut butter", "soy sauce", "garlic", "cucumber"],
        "steps": [
            "Cook the noodles and rinse under cold water.",
            "Whisk peanut butter, soy sauce, garlic and warm water.",
            "Toss with noodles and sliced cucumber.",
        ],
    },
    {
        "id": "grilled-cheese",
        "name": "Grilled Cheese",
        "time_min": 10,
        "servings": 1,
        "tags": ["vegetarian"],
        "ingredients": ["bread", "cheese", "butter"],
        "steps": [
            "Butter the outside of two slices of bread.",
            "Fill with cheese and grill until golden.",
            "Rest one minute before cutting.",
        ],
    },
    {
        "id": "potato-curry",
        "name": "Potato Coconut Curry",
        "time_min": 45,
        "servings": 4,
        "tags": ["vegetarian", "vegan", "gluten-free", "dairy-free"],
        "ingredients": ["potato", "onion", "tomato", "coconut milk", "curry powder"],
        "steps": [
            "Fry onion until soft, then add curry powder.",
            "Add potato, tomato and coconut milk.",
            "Simmer 25 minutes until the potato is tender.",
        ],
    },
    {
        "id": "tuna-salad",
        "name": "Tuna Salad",
        "time_min": 10,
        "servings": 2,
        "tags": ["gluten-free", "dairy-free"],
        "ingredients": ["tuna", "lettuce", "tomato", "olive oil", "lemon"],
        "steps": [
            "Drain the tuna.",
            "Toss lettuce and tomato with olive oil and lemon.",
            "Top with tuna and season.",
        ],
    },
    {
        "id": "spinach-frittata",
        "name": "Spinach Frittata",
        "time_min": 30,
        "servings": 4,
        "tags": ["vegetarian", "gluten-free"],
        "ingredients": ["eggs", "spinach", "onion", "cheese"],
        "steps": [
            "Preheat the oven to 180 C.",
            "Soften onion and spinach in an oven-safe pan.",
            "Add beaten eggs and cheese, bake 15 minutes.",
        ],
    },
]


def normalize(items):
    """Lowercase, trim and deduplicate a list of ingredient or tag strings."""
    seen = []
    for item in items or []:
        value = str(item).strip().lower()
        if value and value not in seen:
            seen.append(value)
    return seen


def find_recipes(ingredients, constraints=None, max_time=None, limit=5):
    """Rank recipes by ingredient coverage, then by missing count and time."""
    have = set(normalize(ingredients))
    wanted = set(normalize(constraints))
    unknown = wanted - set(CONSTRAINTS)
    if unknown:
        raise ValueError("Unknown constraint(s): " + ", ".join(sorted(unknown)))

    results = []
    for recipe in RECIPES:
        if not wanted.issubset(set(recipe["tags"])):
            continue
        if max_time is not None and recipe["time_min"] > int(max_time):
            continue
        needed = [item for item in recipe["ingredients"] if item not in have]
        matched = len(recipe["ingredients"]) - len(needed)
        coverage = matched / len(recipe["ingredients"])
        if matched == 0:
            continue
        results.append(
            {
                "id": recipe["id"],
                "name": recipe["name"],
                "time_min": recipe["time_min"],
                "servings": recipe["servings"],
                "tags": recipe["tags"],
                "score": round(coverage * 100),
                "matched": matched,
                "missing": needed,
                "steps": recipe["steps"],
            }
        )

    results.sort(key=lambda r: (-r["score"], len(r["missing"]), r["time_min"]))
    return results[: max(1, int(limit))]


def llm_suggest(ingredients, constraints=None, max_time=None):
    """Ask an OpenAI-compatible chat model for one extra idea. Returns None offline."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    prompt = (
        "Suggest one practical recipe using mainly these ingredients: "
        + ", ".join(normalize(ingredients))
        + ". Constraints: "
        + (", ".join(normalize(constraints)) or "none")
        + ". Max time: "
        + (str(max_time) + " minutes" if max_time else "any")
        + ". Reply with a name, ingredient list and 3 short steps."
    )
    body = json.dumps(
        {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.7}
    ).encode("utf-8")
    request = urllib.request.Request(
        base + "/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + api_key},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return payload["choices"][0]["message"]["content"].strip()
    except Exception:
        return None