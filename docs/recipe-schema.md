# Kitchen Buddy — Recipe JSON Schema

**Version:** 1.0 (Locked)
**Status:** Frozen — no field additions or removals without a migration plan and version bump
**Last updated:** April 2026

---

## Purpose and Consumers

This document is the contract for the recipe data format. Three systems depend on it:

1. **`data/recipes.json`** — the bundled local recipe database
2. **SwiftData `Recipe` model** — deserializes from this format at launch
3. **Recommendation engine** — reads `pantry_ingredient_ids`, `difficulty_score`, `techniques[]`, `dietary_tags[]`, and timing fields to score recipes

Changes to this schema require: updating this doc, migrating `recipes.json`, and updating the Swift models.

---

## Top-Level Envelope

```json
{
  "version": "1.0",
  "schema_note": "string — free text, for content team only, stripped at parse time",
  "recipes": [ /* array of Recipe objects */ ]
}
```

| Field | Type | Purpose |
|---|---|---|
| `version` | string | Increment only on breaking schema changes |
| `schema_note` | string | Authoring notes; not surfaced to users |
| `recipes` | Recipe[] | The full recipe database |

---

## Recipe Object

### Field Reference

| Field | Type | Constraints | Purpose |
|---|---|---|---|
| `id` | string | kebab-case, globally unique, **immutable once published** | Primary key; referenced in cooking history and SwiftData |
| `title` | string | Non-empty | Display name on recipe cards and in cooking mode |
| `description` | string | Non-empty, 1–3 sentences | Subtitle shown on recommendation cards |
| `cuisine` | string | From controlled vocabulary (see below) | Drives cuisine diversity scoring and Cuisine Passport |
| `difficulty_score` | integer | 1–5 inclusive | Difficulty fit scoring in recommendations |
| `prep_time_minutes` | integer | ≥ 0 | Active hands-on prep time; excludes inactive waiting time |
| `cook_time_minutes` | integer | ≥ 0 | Active on-stove or oven time; excludes inactive waiting time |
| `inactive_time_minutes` | integer | ≥ 0, default `0` | Passive waiting time — see Timing Model below |
| `total_time_minutes` | integer | **Must equal `prep + cook + inactive`** | Displayed on recipe cards; the number shown to users |
| `servings` | integer | ≥ 1 | Displayed; reserved for future quantity scaling |
| `techniques` | string[] | 1+ items, from controlled vocabulary | Powers the Skill Tree; each completed recipe unlocks listed techniques |
| `equipment` | string[] | 1+ items, kebab-case | Shown in recipe detail view |
| `dietary_tags` | string[] | Subset of controlled vocabulary; may be empty `[]` | Used to filter recipes for users with dietary restrictions |
| `pantry_ingredient_ids` | string[] | **Must exactly match the set of `ingredient_id` values in `ingredients[]`** | Pre-computed flat list for fast pantry match scoring — see below |
| `ingredients` | Ingredient[] | 1+ items | Full ingredient list for display and post-cook pantry deduction |
| `steps` | Step[] | 1+ items | Sequential cooking instructions for Cooking Mode |

### Example Recipe Object (abbreviated)

```json
{
  "id": "classic-scrambled-eggs",
  "title": "Classic Scrambled Eggs",
  "description": "Soft, creamy scrambled eggs cooked low and slow.",
  "cuisine": "American",
  "difficulty_score": 1,
  "prep_time_minutes": 2,
  "cook_time_minutes": 5,
  "inactive_time_minutes": 0,
  "total_time_minutes": 7,
  "servings": 2,
  "techniques": ["scramble"],
  "equipment": ["nonstick-skillet", "spatula"],
  "dietary_tags": ["gluten-free", "nut-free", "shellfish-free", "vegetarian"],
  "pantry_ingredient_ids": ["eggs", "kosher-salt", "unsalted-butter"],
  "ingredients": [
    { "ingredient_id": "eggs", "name": "Eggs", "quantity": 4, "unit": "large", "preparation": null },
    { "ingredient_id": "unsalted-butter", "name": "Butter", "quantity": 1, "unit": "tbsp", "preparation": null },
    { "ingredient_id": "kosher-salt", "name": "Kosher Salt", "quantity": 0.25, "unit": "tsp", "preparation": null }
  ],
  "steps": [
    { "text": "Crack eggs into a bowl and whisk until fully combined.", "timer_minutes": null },
    { "text": "Melt butter in a nonstick skillet over low heat.", "timer_minutes": null },
    { "text": "Add eggs and cook slowly, stirring constantly, until just set.", "timer_minutes": 5 }
  ]
}
```

---

## Ingredient Object

| Field | Type | Constraints | Purpose |
|---|---|---|---|
| `ingredient_id` | string | kebab-case; must resolve to an entry in `data/ingredients.json` | The join key used for pantry matching |
| `name` | string | Non-empty; should match the canonical name in `data/ingredients.json` | Display name shown in the ingredient list and cooking mode |
| `quantity` | number | Positive | Amount needed |
| `unit` | string | e.g. `"cups"`, `"tbsp"`, `"tsp"`, `"oz"`, `"lbs"`, `"whole"`, `"large"`, `"cloves"`, `"sprigs"`, `"slices"` | Unit of measure |
| `preparation` | string \| null | Optional | Prep note shown in parentheses: `"minced"`, `"diced"`, `"juiced"`, `"softened"`, `"peeled and cubed"` |

---

## Step Object

| Field | Type | Constraints | Purpose |
|---|---|---|---|
| `text` | string | Non-empty; written to be read aloud comfortably | The full instruction text; spoken by AVSpeechSynthesizer in Cooking Mode |
| `timer_minutes` | number \| null | Positive when set | When non-null, Cooking Mode auto-offers a countdown timer after reading this step |

---

## Timing Model

Kitchen Buddy distinguishes between **active** time and **inactive** time.

| Field | Meaning |
|---|---|
| `prep_time_minutes` | Time the cook is actively working before heat is applied: chopping, measuring, marinating setup |
| `cook_time_minutes` | Time spent actively at the stove or monitoring an oven |
| `inactive_time_minutes` | Time the cook is **waiting**: marinating, proofing, chilling, freezing, resting |
| `total_time_minutes` | `prep + cook + inactive` — what users see on the recipe card |

**Rule:** `total_time_minutes` must always equal `prep_time_minutes + cook_time_minutes + inactive_time_minutes`. If it doesn't, the data is invalid.

**When to use `inactive_time_minutes`:**

| Scenario | Example |
|---|---|
| Marinating | Chicken tikka masala (120 min marinade) |
| Bread proofing / lamination | French croissants (1,540 min overnight) |
| Air-drying | Peking duck (1,380 min) |
| Chilling or freezing | Baked Alaska (245 min freeze) |
| Resting after cook | Herb-crusted lamb (30 min rest) |

**Display guidance:**
- Recipe cards show `total_time_minutes` with "total" label
- When `inactive_time_minutes > 0`, recipe detail should show "X min active + Y min inactive"
- Cooking Mode timer only tracks active steps; does not count down the full inactive period

---

## `pantry_ingredient_ids` — Source of Truth Rule

**What it is:** A flat, deduplicated, sorted array of every `ingredient_id` that appears in the `ingredients[]` array for this recipe.

**Why it exists as a separate field:** The recommendation engine runs on every home screen open. Having a pre-flattened ID set means pantry match percentage is computed as a simple set intersection — `Set(recipe.pantryIngredientIds).intersection(userPantry)` — with no object graph traversal. This is the performance-critical path.

**The rule:** `pantry_ingredient_ids` is **not a freehand field**. After any ingredient edit, it must be regenerated as:

```python
sorted(set(ing["ingredient_id"] for ing in recipe["ingredients"]))
```

**Validation:** A recipe is invalid if `pantry_ingredient_ids` differs from the sorted set of `ingredient_id` values in `ingredients[]`.

---

## Controlled Vocabularies

### `cuisine`

| Value | Notes |
|---|---|
| `"American"` | |
| `"French"` | |
| `"Italian"` | |
| `"Mexican"` | |
| `"Chinese"` | |
| `"Japanese"` | |
| `"Thai"` | |
| `"Indian"` | |
| `"Greek"` | |
| `"Spanish"` | |
| `"Middle Eastern"` | |
| `"Korean"` | |
| `"Vietnamese"` | |
| `"Moroccan"` | |
| `"Japanese-American"` | For fusion dishes |

> **Authoring note:** Do not use `"Asian"` as a cuisine — it is too broad to be useful for Cuisine Passport tracking. Use the specific cuisine instead.

### `difficulty_score`

| Score | Label | Description | Example Techniques |
|---|---|---|---|
| 1 | Foundations | Basic techniques, hard to fail | boil, fry, scramble, toast |
| 2 | Building Skills | Some technique required | sauté, roast, simmer, chop |
| 3 | Intermediate | Multiple techniques, timing matters | braise, deglaze, reduce, marinate, sear |
| 4 | Challenging | Precision required, common failure points | make a roux, emulsify, temper, make fresh pasta |
| 5 | Advanced / Mastery | Complex multi-step, professional techniques | sous vide, laminate dough, ferment, make stock from scratch |

### `techniques`

All technique values must come from the Skill Tree vocabulary. Current valid values:

`bake`, `boil`, `braise`, `chop`, `cure`, `deglaze`, `emulsify`, `ferment`, `fold-baking`, `fry`, `knead`, `laminate`, `make-a-roux`, `make-fresh-pasta`, `make-stock`, `marinate`, `reduce`, `roast`, `saute`, `scramble`, `sear`, `simmer`, `sous-vide`, `stir-fry`, `temper`, `toast`

> Add new technique values to this list when a new recipe introduces one not yet covered. New values automatically create a new Skill Tree node for users.

### `dietary_tags`

| Value | Meaning |
|---|---|
| `"gluten-free"` | Contains no gluten-containing ingredients |
| `"dairy-free"` | Contains no dairy products |
| `"vegetarian"` | Contains no meat or fish |
| `"vegan"` | Contains no animal products of any kind |
| `"nut-free"` | Contains no tree nuts, peanuts, or nut-derived ingredients |
| `"shellfish-free"` | Contains no shellfish or shellfish-derived ingredients (e.g. oyster sauce) |

Empty `dietary_tags: []` is valid — it means no tags apply to this recipe. It is not an error.

> **Safety note:** Dietary tags are safety-relevant for users with allergies. Omitting a tag that applies is a data quality issue. When in doubt, do not add the tag rather than tagging incorrectly.

---

## Authoring Checklist

When adding a new recipe, verify all of the following before committing:

- [ ] `id` is kebab-case, globally unique, and will never need to change
- [ ] `cuisine` is from the controlled vocabulary (no `"Asian"`)
- [ ] `difficulty_score` matches the technique tier table
- [ ] `techniques[]` uses only values from the controlled vocabulary
- [ ] `inactive_time_minutes` is set correctly (non-zero for any recipe with marinating, proofing, chilling, resting)
- [ ] `total_time_minutes == prep + cook + inactive` (arithmetic must be exact)
- [ ] All `ingredient_id` values resolve to entries in `data/ingredients.json`
- [ ] `pantry_ingredient_ids` is exactly `sorted(set(ingredient_ids from ingredients[]))`
- [ ] `dietary_tags` are accurate (especially allergen tags: nut-free, shellfish-free)
- [ ] Steps are written to be read aloud comfortably (no abbreviations, no visual-only cues like "see photo")

---

## Data Quality Validation

Run these one-liners to catch errors before committing:

```bash
# Check timing math
python3 -c "
import json
data = json.load(open('data/recipes.json'))
errors = [(r['id'], r['prep_time_minutes']+r['cook_time_minutes']+r['inactive_time_minutes'], r['total_time_minutes'])
          for r in data['recipes']
          if r['prep_time_minutes']+r['cook_time_minutes']+r['inactive_time_minutes'] != r['total_time_minutes']]
print('Timing errors:', errors or 'none')
"

# Check pantry_ingredient_ids sync
python3 -c "
import json
data = json.load(open('data/recipes.json'))
errors = [r['id'] for r in data['recipes']
          if sorted(set(i['ingredient_id'] for i in r['ingredients'])) != r['pantry_ingredient_ids']]
print('Pantry sync errors:', errors or 'none')
"
```
