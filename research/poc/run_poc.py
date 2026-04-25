"""
Kitchen Buddy — Gemma 4 Phase 0 POC
Test harness: runs all 15 recipes through Tasks 1, 2, and 3.
Saves raw outputs and a summary report.
"""

import json
import time
import os
import urllib.request
import urllib.error
from prompts import TASK1_SYSTEM, TASK2_SYSTEM, TASK3_SYSTEM

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "gemma4:e4b"
CORPUS_PATH = "recipes/corpus.json"
OUTPUT_DIR = "results"

# Task 2 substitution targets — one per recipe chosen to stress-test the model
SUBSTITUTION_TARGETS = {
    "r01": "unsalted butter",
    "r02": "heavy cream",
    "r03": "heavy cream",
    "r04": "Burgundy wine",
    "r05": "unsalted butter",
    "r06": "mirin",
    "r07": "coconut oil",
    "r08": "fresh thyme",
    "r09": "sourdough bread",
    "r10": "feta cheese",
    "r11": "Shaoxing wine",
    "r12": "fresh dill",
    "r13": "heavy cream",
    "r14": "sour cream",
    "r15": "active sourdough starter",
}


def ollama_generate(prompt: str, timeout: int = 120) -> dict:
    payload = json.dumps({
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.1}
    }).encode()

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    start = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = json.loads(resp.read())
    elapsed = time.time() - start

    return {
        "response": raw.get("response", ""),
        "elapsed_sec": round(elapsed, 2),
        "eval_count": raw.get("eval_count", 0),
        "prompt_eval_count": raw.get("prompt_eval_count", 0),
    }


def try_parse_json(text: str) -> tuple:
    """Attempt to parse JSON from model output. Returns (parsed, error)."""
    text = text.strip()
    # Strip markdown code fences if present
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
    try:
        return json.loads(text), None
    except json.JSONDecodeError as e:
        return None, str(e)


def run_task1(recipe: dict) -> dict:
    prompt = f"{TASK1_SYSTEM}\n\n{recipe['text']}"
    result = ollama_generate(prompt)
    parsed, error = try_parse_json(result["response"])
    return {
        "recipe_id": recipe["id"],
        "recipe_label": recipe["label"],
        "task": "task1",
        "raw_response": result["response"],
        "parsed": parsed,
        "parse_error": error,
        "elapsed_sec": result["elapsed_sec"],
        "eval_count": result["eval_count"],
    }


def run_task2(recipe: dict, missing_ingredient: str) -> dict:
    ingredients_list = recipe["text"]
    prompt = (
        f"{TASK2_SYSTEM}\n\n"
        f"Recipe: {recipe['label'].split('—')[1].strip()}\n"
        f"Missing ingredient: {missing_ingredient}\n"
        f"Recipe text:\n{recipe['text']}"
    )
    result = ollama_generate(prompt)
    parsed, error = try_parse_json(result["response"])
    return {
        "recipe_id": recipe["id"],
        "recipe_label": recipe["label"],
        "task": "task2",
        "missing_ingredient": missing_ingredient,
        "raw_response": result["response"],
        "parsed": parsed,
        "parse_error": error,
        "elapsed_sec": result["elapsed_sec"],
        "eval_count": result["eval_count"],
    }


def run_task3(recipe: dict, task1_parsed: dict, task2_parsed: dict, missing_ingredient: str) -> dict:
    if not task1_parsed or not task2_parsed:
        return {
            "recipe_id": recipe["id"],
            "recipe_label": recipe["label"],
            "task": "task3",
            "skipped": True,
            "reason": "task1 or task2 failed to parse — cannot run task3",
        }

    substitutions = task2_parsed.get("substitutions", [])
    if not substitutions:
        return {
            "recipe_id": recipe["id"],
            "recipe_label": recipe["label"],
            "task": "task3",
            "skipped": True,
            "reason": "task2 returned no substitutions",
        }

    best_sub = substitutions[0]
    prompt = (
        f"{TASK3_SYSTEM}\n\n"
        f"Original recipe JSON:\n{json.dumps(task1_parsed, indent=2)}\n\n"
        f"Substitution:\n"
        f"- Remove: {missing_ingredient}\n"
        f"- Replace with: {best_sub.get('substitute', '')}\n"
        f"- Quantity adjustment: {best_sub.get('quantity_adjustment', '')}\n"
        f"- Known impact: {best_sub.get('impact', '')}"
    )
    result = ollama_generate(prompt, timeout=180)
    parsed, error = try_parse_json(result["response"])
    return {
        "recipe_id": recipe["id"],
        "recipe_label": recipe["label"],
        "task": "task3",
        "substitution_applied": best_sub.get("substitute", ""),
        "raw_response": result["response"],
        "parsed": parsed,
        "parse_error": error,
        "elapsed_sec": result["elapsed_sec"],
        "eval_count": result["eval_count"],
    }


def score_task1(result: dict) -> dict:
    """Score a Task 1 result on required fields and data quality."""
    required_fields = [
        "title", "cuisine", "difficulty_score", "techniques",
        "ingredients", "steps", "equipment", "dietary_tags", "total_time_minutes"
    ]
    score = {"recipe_id": result["recipe_id"], "task": "task1"}

    if result.get("parse_error"):
        score["json_valid"] = False
        score["fields_present"] = 0
        score["fields_total"] = len(required_fields)
        score["has_ingredients"] = False
        score["has_steps"] = False
        score["difficulty_in_range"] = False
        score["pass"] = False
        return score

    p = result["parsed"]
    fields_present = sum(1 for f in required_fields if f in p and p[f] is not None)
    score["json_valid"] = True
    score["fields_present"] = fields_present
    score["fields_total"] = len(required_fields)
    score["has_ingredients"] = isinstance(p.get("ingredients"), list) and len(p["ingredients"]) > 0
    score["has_steps"] = isinstance(p.get("steps"), list) and len(p["steps"]) > 0
    score["difficulty_in_range"] = isinstance(p.get("difficulty_score"), int) and 1 <= p["difficulty_score"] <= 5
    score["ingredient_ids_hyphenated"] = all(
        "-" in ing.get("id", "") for ing in p.get("ingredients", []) if ing.get("id")
    ) if p.get("ingredients") else False
    score["pass"] = (
        score["json_valid"]
        and score["fields_present"] == len(required_fields)
        and score["has_ingredients"]
        and score["has_steps"]
        and score["difficulty_in_range"]
    )
    return score


def score_task2(result: dict) -> dict:
    score = {"recipe_id": result["recipe_id"], "task": "task2"}
    if result.get("parse_error") or result.get("skipped"):
        score["json_valid"] = False
        score["has_substitutions"] = False
        score["substitution_count"] = 0
        score["has_impact"] = False
        score["pass"] = False
        return score

    p = result["parsed"]
    subs = p.get("substitutions", [])
    score["json_valid"] = True
    score["has_substitutions"] = len(subs) > 0
    score["substitution_count"] = len(subs)
    score["has_impact"] = all("impact" in s and s["impact"] for s in subs)
    score["has_confidence"] = all("confidence" in s for s in subs)
    score["pass"] = score["json_valid"] and score["has_substitutions"] and score["has_impact"]
    return score


def score_task3(result: dict) -> dict:
    score = {"recipe_id": result["recipe_id"], "task": "task3"}
    if result.get("skipped"):
        score["skipped"] = True
        score["pass"] = None  # N/A
        return score
    if result.get("parse_error"):
        score["json_valid"] = False
        score["has_notes"] = False
        score["pass"] = False
        return score

    p = result["parsed"]
    score["json_valid"] = True
    score["has_notes"] = bool(p.get("substitution_notes"))
    score["has_steps"] = isinstance(p.get("steps"), list) and len(p["steps"]) > 0
    score["has_ingredients"] = isinstance(p.get("ingredients"), list) and len(p["ingredients"]) > 0
    score["pass"] = score["json_valid"] and score["has_notes"] and score["has_steps"]
    return score


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for task in ["task1", "task2", "task3"]:
        os.makedirs(f"{OUTPUT_DIR}/{task}", exist_ok=True)

    with open(CORPUS_PATH) as f:
        recipes = json.load(f)

    all_scores = []
    total = len(recipes)

    for i, recipe in enumerate(recipes, 1):
        rid = recipe["id"]
        print(f"\n[{i}/{total}] {recipe['label']}")

        # Task 1
        print(f"  Task 1...", end=" ", flush=True)
        t1 = run_task1(recipe)
        with open(f"{OUTPUT_DIR}/task1/{rid}.json", "w") as f:
            json.dump(t1, f, indent=2)
        s1 = score_task1(t1)
        all_scores.append(s1)
        status = "PASS" if s1["pass"] else "FAIL"
        print(f"{status} ({t1['elapsed_sec']}s, {t1.get('eval_count',0)} tokens)")

        # Task 2
        missing = SUBSTITUTION_TARGETS.get(rid, "butter")
        print(f"  Task 2 (sub: {missing})...", end=" ", flush=True)
        t2 = run_task2(recipe, missing)
        with open(f"{OUTPUT_DIR}/task2/{rid}.json", "w") as f:
            json.dump(t2, f, indent=2)
        s2 = score_task2(t2)
        all_scores.append(s2)
        status = "PASS" if s2["pass"] else "FAIL"
        print(f"{status} ({t2['elapsed_sec']}s)")

        # Task 3 (depends on task 1 + 2 parsed output)
        print(f"  Task 3...", end=" ", flush=True)
        t3 = run_task3(recipe, t1.get("parsed"), t2.get("parsed"), missing)
        with open(f"{OUTPUT_DIR}/task3/{rid}.json", "w") as f:
            json.dump(t3, f, indent=2)
        s3 = score_task3(t3)
        all_scores.append(s3)
        if s3.get("skipped"):
            print("SKIPPED (upstream failure)")
        else:
            status = "PASS" if s3["pass"] else "FAIL"
            print(f"{status} ({t3.get('elapsed_sec', '?')}s)")

    # Summary report
    t1_scores = [s for s in all_scores if s["task"] == "task1"]
    t2_scores = [s for s in all_scores if s["task"] == "task2"]
    t3_scores = [s for s in all_scores if s["task"] == "task3" and not s.get("skipped")]

    t1_pass = sum(1 for s in t1_scores if s["pass"])
    t2_pass = sum(1 for s in t2_scores if s["pass"])
    t3_pass = sum(1 for s in t3_scores if s["pass"])
    t3_total = len(t3_scores)

    report = {
        "model": MODEL,
        "total_recipes": total,
        "task1": {
            "pass": t1_pass,
            "total": total,
            "pass_rate": round(t1_pass / total, 2),
            "json_valid": sum(1 for s in t1_scores if s.get("json_valid")),
            "all_fields_present": sum(1 for s in t1_scores if s.get("fields_present") == s.get("fields_total")),
        },
        "task2": {
            "pass": t2_pass,
            "total": total,
            "pass_rate": round(t2_pass / total, 2),
        },
        "task3": {
            "pass": t3_pass,
            "total": t3_total,
            "skipped": total - t3_total,
            "pass_rate": round(t3_pass / t3_total, 2) if t3_total > 0 else None,
        },
        "individual_scores": all_scores,
    }

    with open(f"{OUTPUT_DIR}/summary.json", "w") as f:
        json.dump(report, f, indent=2)

    print("\n" + "="*60)
    print(f"RESULTS — {MODEL}")
    print("="*60)
    print(f"Task 1 (recipe → JSON):       {t1_pass}/{total} passed ({round(t1_pass/total*100)}%)")
    print(f"Task 2 (substitution):        {t2_pass}/{total} passed ({round(t2_pass/total*100)}%)")
    print(f"Task 3 (recipe adjustment):   {t3_pass}/{t3_total} passed ({round(t3_pass/t3_total*100) if t3_total else 'N/A'}%)")
    print(f"\nFull results saved to: {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
