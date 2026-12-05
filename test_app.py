import unittest

from app import app
from recipe_engine import CONSTRAINTS, RECIPES, find_recipes


class RecipeEngineTests(unittest.TestCase):
    def test_dataset_has_at_least_eight_recipes(self):
        self.assertGreaterEqual(len(RECIPES), 8)
        self.assertEqual(len({r["id"] for r in RECIPES}), len(RECIPES))

    def test_best_match_for_pasta_ingredients(self):
        results = find_recipes(["pasta", "tomato", "garlic", "olive oil"])
        self.assertTrue(results)
        self.assertEqual(results[0]["id"], "tomato-pasta")
        self.assertEqual(results[0]["score"], 80)

    def test_vegan_filter_excludes_omelette(self):
        results = find_recipes(["eggs", "onion", "tomato", "cheese"], ["vegan"])
        self.assertTrue(all("vegan" in r["tags"] for r in results))
        self.assertNotIn("veggie-omelette", [r["id"] for r in results])

    def test_max_time_filter(self):
        results = find_recipes(["potato", "onion", "tomato"], max_time=20)
        self.assertTrue(all(r["time_min"] <= 20 for r in results))
        self.assertNotIn("potato-curry", [r["id"] for r in results])

    def test_limit_and_sorting(self):
        results = find_recipes(["tomato", "onion", "garlic"], limit=2)
        self.assertLessEqual(len(results), 2)
        scores = [r["score"] for r in results]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_unknown_constraint_raises(self):
        with self.assertRaises(ValueError):
            find_recipes(["rice"], ["keto"])

    def test_known_constraints_constant(self):
        self.assertIn("gluten-free", CONSTRAINTS)


class RecipeApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_index_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Recipe Generator", response.data)

    def test_list_recipes(self):
        response = self.client.get("/api/recipes")
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.get_json()["count"], 8)

    def test_match_accepts_string_ingredients(self):
        response = self.client.post("/api/match", json={"ingredients": "pasta, tomato, garlic"})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertGreater(data["count"], 0)
        self.assertEqual(data["matches"][0]["id"], "tomato-pasta")

    def test_match_requires_ingredients(self):
        response = self.client.post("/api/match", json={"ingredients": []})
        self.assertEqual(response.status_code, 400)

    def test_match_rejects_bad_time(self):
        response = self.client.post("/api/match", json={"ingredients": ["rice"], "max_time": "soon"})
        self.assertEqual(response.status_code, 400)

    def test_offline_ai_request_is_safe(self):
        response = self.client.post(
            "/api/match",
            json={"ingredients": ["dragonfruit"], "use_ai": True},
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["count"], 0)
        self.assertFalse(data["ai_available"])


if __name__ == "__main__":
    unittest.main()