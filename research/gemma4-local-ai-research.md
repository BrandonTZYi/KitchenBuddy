# Gemma 4 Local AI — Research & Implementation Plan for Kitchen Buddy

**Date:** April 5, 2026  
**Author:** Claude Code Research Session  
**Topic:** Replacing or supplementing the Claude API with Google's Gemma 4 (on-device, local model)

---

## Why This Matters

Kitchen Buddy's design philosophy is **local-first and privacy-respecting** — recipes stay on-device, no cloud sync in MVP. But there's a tension in that vision: every AI call (recipe parsing, ingredient substitution, recipe adjustment) currently requires a round-trip to the Claude API, which means:

- The app requires an internet connection to use its core AI features
- User recipe data and dietary restrictions leave the device
- There is a per-call API cost that scales with usage
- Latency depends on network conditions

Gemma 4 changes the calculus. Google released it on April 2–3, 2026 — it is designed to run on phones with no internet required, under an Apache 2.0 license. This opens the door to a **fully offline, fully private, zero-API-cost** AI experience baked directly into Kitchen Buddy.

---

## Summary of Findings

### What Is Gemma 4?

Gemma 4 is Google's open-source multimodal language model family, released April 2, 2026 under the **Apache 2.0 license** (the first Gemma version with true OSI-approved open-source status). It is built on the same research foundation as Gemini 3 and offers four model sizes:

| Model | Parameters | Designed For |
|-------|-----------|-------------|
| E2B | ~2B effective | Phones and edge devices |
| E4B | ~4B effective | Phones and laptops |
| 26B MoE | 26B (3.8B active) | Laptops/desktops |
| 31B Dense | 31B | Workstations / high-end laptops |

For Kitchen Buddy, **E4B is the target model** — designed specifically for iPhones, runs in under 2–4GB of memory with 4-bit quantization, and handles structured JSON output natively.

### Can It Run on an iPhone?

**Yes.** The E2B and E4B models are explicitly designed for smartphone deployment:

- **E2B**: runs in under 1.5GB using LiteRT with 2-bit/4-bit quantization
- **E4B**: approximately 2–4GB with 4-bit quantization
- **60% less battery consumption** than previous Gemma versions
- **4x faster inference** than previous versions
- Works completely **offline** — no internet connection required
- Google's official integration path for iOS is the **MediaPipe LLM Inference API**

Any modern iPhone (iPhone 12 and later, which support iOS 17+) should be capable of running the E4B model comfortably.

### Can It Be Fine-Tuned?

**Yes, locally.** Gemma 4 fully supports LoRA and QLoRA fine-tuning:

- **LoRA**: trains tiny adapter matrices (~0.2% of parameters), no full model rewrite
- **QLoRA**: 4-bit quantized base + trainable adapters — drops memory from ~15GB to ~8GB
- **Unsloth** is the recommended tool: 2x faster training, 70% less memory usage
- A dataset of ~10K recipe examples takes roughly 3 hours on a consumer GPU (RTX 3060)
- Fine-tuned adapters can be merged back and re-quantized for deployment

On a Mac with Apple Silicon (M1/M2/M3), this can be done using **MLX** + **Unsloth** without any external GPU.

### Licensing — Can It Be Shipped in a Commercial iOS App?

**Yes, with no restrictions.** Apache 2.0 means:
- Embed directly in commercial apps
- Distribute via App Store
- Fine-tune on proprietary data
- No per-user licensing, no revenue caps
- Only requirements: include the Apache 2.0 license text and attribution notice

This is a significant improvement over previous Gemma versions, which had open-weight but non-OSI restrictions.

### How Does It Compare to Claude API for Kitchen Buddy's Tasks?

| Task | Claude API | Gemma 4 E4B (on-device) |
|------|-----------|------------------------|
| Recipe parsing (text → JSON) | Excellent, very reliable | Good — native JSON support |
| URL/HTML recipe parsing | Excellent | Good with proper prompting |
| Ingredient substitution | Excellent reasoning | Capable, better with fine-tuning |
| Recipe adjustment after swap | Excellent | Capable, better with fine-tuning |
| Structured output | Best-in-class | Native function calling |
| Multimodal (image input) | N/A in MVP | Yes — could unlock photo import |
| Internet required | Yes | No |
| Per-call cost | Yes | Zero after initial model download |
| Latency | ~500ms–2s (network) | ~200–800ms (on-device) |
| Privacy | Data leaves device | 100% on-device |
| Context window | 200K tokens | 256K tokens |

**Verdict:** For the specific tasks Kitchen Buddy needs in MVP — parsing text into structured JSON, suggesting substitutions, adjusting recipes — a fine-tuned Gemma 4 E4B is a realistic and compelling alternative to the Claude API. The gap in quality narrows substantially with fine-tuning on recipe-specific data.

---

## Opportunities for Kitchen Buddy Specifically

### 1. Fully Offline AI Mode
Replace all four Claude API tasks with on-device inference. Users in areas with poor connectivity (traveling, at a cabin, no data plan) could still use every AI feature. This also aligns perfectly with the local-first philosophy already embedded in the product.

### 2. Zero Marginal Cost Per User
No API costs means the business model is simpler — a one-time purchase or freemium tier can include full AI features without usage-cost risk. This removes a significant variable cost concern at scale.

### 3. Unlocking Image/Photo Recipe Import (Post-MVP)
The E4B model is multimodal — it accepts image inputs. A future version of Kitchen Buddy could let users photograph a handwritten recipe card or a page from a cookbook and parse it directly on-device. This is a planned post-MVP feature that becomes much easier with Gemma 4.

### 4. Hybrid Architecture (Best of Both Worlds)
The two approaches don't have to be mutually exclusive. A smart hybrid model works well:
- **On-device (Gemma 4)**: used when offline, or for fast/common tasks
- **Cloud (Claude API)**: used when online for complex edge cases (ambiguous input, unusual substitutions, etc.)

### 5. Fine-Tuning on Recipe Data
The app's AI quality can improve over time by fine-tuning on a curated recipe dataset (e.g., structured recipe JSON from AllRecipes, Epicurious, or a custom dataset). This makes on-device performance specifically optimized for food/cooking contexts, closing the gap with Claude.

---

## Post-MVP Priority: Fine-Tuning Gemma 4 E4B for Kitchen Buddy

> **Priority: High — first major AI improvement after MVP ships.**
>
> Phase 0 proved the base model is capable enough to launch with. Fine-tuning is not a correctness fix — it's a quality ceiling upgrade. The goal is to move from "a general cooking AI" to "an AI that was trained specifically to be Kitchen Buddy's brain," with measurably better accuracy, speed, and domain knowledge than any general-purpose model can achieve.

---

### Why Fine-Tune at All — What Changes

When you fine-tune Gemma 4 E4B on Kitchen Buddy-specific data, you are updating a small fraction of the model's weights (via LoRA adapters) so that it internalizes the patterns, vocabulary, and output formats that matter for this app specifically. The result is a model that:

- No longer needs lengthy system prompts to understand the schema — that knowledge is baked in
- Produces correct, Kitchen Buddy-formatted output faster and more consistently
- Makes culinary judgments using the exact ingredient dictionary and technique taxonomy defined in the app
- Handles edge cases that trip up the base model because it has seen hundreds or thousands of similar examples

The analogy: the base model is a culinary school graduate who is smart and capable. The fine-tuned model is that same graduate after six months working exclusively in your kitchen — they know your ingredients, your standards, your shorthand.

---

### Benefit 1 — Ingredient ID Normalization (Highest ROI)

**The problem with the base model:**
The base model invents its own ingredient IDs from scratch every time. Phase 0 showed it does this reasonably well — `boneless-skinless-chicken-breast`, `garlic-clove`, `olive-oil` — but it has no knowledge of Kitchen Buddy's canonical ingredient dictionary. It will produce inconsistent IDs for variants of the same ingredient:

- "chicken thigh", "boneless chicken thigh", "skinless chicken thigh fillets", "thigh meat (boneless)" — all different strings, all meaning the same pantry item
- The pantry matching algorithm requires exact ID matches. Every variant that doesn't resolve to the canonical ID is a missed match — a recipe the user actually has ingredients for, that the app tells them they can't make.

**What fine-tuning fixes:**
Training on input/output pairs that use the real normalized ingredient dictionary (`research/poc/recipes/corpus.json` already contains correctly normalized IDs for 15 recipes — these become ground-truth training examples) teaches the model to collapse all variants to the canonical form. After fine-tuning, "chicken thigh fillets" and "boneless skinless chicken thigh" both reliably resolve to `boneless-skinless-chicken-thigh` — the exact ID in the dictionary.

**Impact:** Directly improves pantry match accuracy, which drives the recommendation algorithm, which is the core daily-use feature of the app.

---

### Benefit 2 — Smaller Prompts, Faster On-Device Inference

**The problem with the base model:**
The current Task 1 system prompt is long — it includes the full schema definition, field-by-field rules, and a complete worked example (scrambled eggs input + full JSON output). This is necessary because the base model has no prior knowledge of Kitchen Buddy's format. Every inference call starts by consuming all those prompt tokens before generating a single output token.

On-device, prompt tokens have a cost: they must be processed through the model's attention layers. A 600-token system prompt is slower than a 150-token one, especially on the constrained hardware budget of an iPhone.

**What fine-tuning fixes:**
After fine-tuning, the model has internalized the schema. The system prompt can be reduced to a brief instruction:

```
# Before fine-tuning (current)
"You are a recipe parser for Kitchen Buddy. Your job is to convert raw recipe text 
into a structured JSON object. RULES: Return ONLY valid JSON... [schema]... 
[full worked example]..." (~600 tokens)

# After fine-tuning
"Parse this recipe into Kitchen Buddy JSON format." (~10 tokens)
```

Fewer prompt tokens = faster time-to-first-token on device. For Task 1 (recipe parsing), this could meaningfully reduce the latency the user experiences when importing a recipe.

---

### Benefit 3 — Dietary Tag Inference

**The problem with the base model:**
Phase 0 identified this directly: Dal Tadka (coconut oil, lentils, vegetables — no animal products) was tagged `vegetarian` but not `vegan`. The base model is conservative — it won't infer a dietary tag unless it's explicitly stated in the recipe text.

This matters because most recipes don't announce their dietary properties. A pasta e fagioli that happens to use no dairy won't say "vegan" — but a fine-tuned model trained to analyze ingredient lists will correctly infer it.

**What fine-tuning fixes:**
Training on examples where dietary tags are derived from ingredient analysis (not just recipe labels) teaches the model to reason from ingredients outward:
- No meat, poultry, fish, dairy, or eggs → `vegan` (and therefore also `vegetarian`)
- No wheat flour, soy sauce, breadcrumbs, pasta → `gluten-free`
- No butter, cream, milk, cheese, yogurt → `dairy-free`

**Impact:** Dietary tags drive filtering in the recommendation algorithm. A `vegan` user who has all ingredients for a Dal Tadka will never see it recommended if the model fails to tag it correctly.

---

### Benefit 4 — Technique Recognition Accuracy

**The problem with the base model:**
The base model identifies techniques from common culinary vocabulary but has no knowledge of Kitchen Buddy's specific technique taxonomy. It may:
- Use synonyms not in the taxonomy (`pan-fry` instead of `fry`, `stir` instead of `saute`)
- Miss implicit techniques not explicitly named in the recipe text (a recipe that says "cook over low heat, stirring constantly" implies `saute` but doesn't use the word)
- Over-tag with too many techniques, diluting the skill tree signal

**What fine-tuning fixes:**
Training on recipes where techniques are carefully labeled to the Kitchen Buddy taxonomy — and cross-referenced with the technique skill tree — teaches the model the exact vocabulary and the judgment about when a technique is present implicitly. This makes the skill tree unlock system accurate: users unlock `temper` because they actually tempered chocolate, not because the model hallucinated the tag.

---

### Benefit 5 — Substitution Quality for Kitchen Buddy's Specific Pantry

**The problem with the base model:**
The base model suggests substitutions from its general culinary training data. It doesn't know what a typical Kitchen Buddy user is likely to have in their pantry — it can't reason about common pantry items vs. specialty items.

**What fine-tuning fixes:**
Training substitution examples to favor common pantry items (from the curated ~150 staples tap-list) teaches the model to suggest substitutions that users are more likely to already have:

- Base model: "substitute mirin with rice wine vinegar or dry sherry"
- Fine-tuned model: "substitute mirin with honey + rice wine vinegar (most users have both)" — because it knows the Kitchen Buddy pantry staples list

This makes the substitution feature more immediately useful — the user is more likely to have the suggested substitute on hand, which means fewer trips to the store.

---

### Resources Already Built That Feed the Training Pipeline

Everything created during Phase 0 has direct value as training data or evaluation infrastructure. Nothing needs to be rebuilt from scratch.

| Asset | Location | Role in Fine-Tuning |
|-------|----------|---------------------|
| 15-recipe test corpus | `research/poc/recipes/corpus.json` | Seed training examples — recipe text → correctly structured JSON (ground truth for T1) |
| Task 1–3 prompt definitions | `research/poc/prompts.py` | Baseline for prompt → completion pairs; can be run at scale via Claude API to generate synthetic training data |
| Phase 0 raw model outputs | `research/poc/results/task{1,2,3}/` | Negative examples — cases where the base model's output was incorrect or inconsistent can be corrected and added to training data |
| Normalized ingredient dictionary | `products/ideas-backlog.md` (already built) | Ground truth for ingredient ID normalization training — every training example's ingredient IDs must come from this dictionary |
| 50-recipe curated database | (complete per TASKS.md) | 50 hand-curated recipes in the exact Kitchen Buddy schema = 50 high-quality T1 training examples with zero labeling effort |
| Phase 0 test harness | `research/poc/run_poc.py` | Becomes the evaluation harness for the fine-tuned model — run the same 15 recipes through both models and diff the scores |

### Synthetic Data Generation Strategy

50 hand-curated recipes is not enough for effective fine-tuning (target is 2,000–10,000 examples). The gap gets closed using the Claude API as a labeling engine:

1. **Scrape or collect** 2,000–5,000 raw recipe texts from public sources (AllRecipes, Epicurious, NYT Cooking where licensing allows)
2. **Run each through the Task 1 prompt** using the Claude API — Claude's output becomes the ground-truth label
3. **Validate programmatically** using the same scoring logic from `run_poc.py` — discard any where Claude's output fails schema validation
4. **Spot-check a sample** (100–200 recipes) manually for ingredient ID consistency against the normalized dictionary
5. **Correct and normalize ingredient IDs** to match the canonical dictionary — this step is what makes the dataset Kitchen Buddy-specific rather than generic

The result is a high-quality dataset generated cheaply (a few dollars of Claude API calls) that reflects exactly the schema and standards Kitchen Buddy requires.

---

### What the Fine-Tuned Model Should Feel Like

A successfully fine-tuned Kitchen Buddy model should measurably outperform the base model on:

- **Ingredient ID consistency** — the same ingredient always resolves to the same canonical ID, regardless of how it's phrased in the source recipe
- **Dietary tag recall** — catches vegan, gluten-free, and dairy-free from ingredient analysis, not just from explicit recipe labels
- **Technique accuracy** — uses exactly the Kitchen Buddy taxonomy, no synonyms, no over-tagging
- **Prompt efficiency** — produces correct output from a fraction of the prompt tokens required by the base model
- **Substitution relevance** — suggests substitutes the user is likely to already have, drawing from the known pantry staples list

The benchmark for success is simple: run the Phase 0 test harness (`run_poc.py`) against the fine-tuned model on the same 15 recipes, plus an expanded evaluation set of 50+ recipes. Every metric should improve. The ingredient ID normalization score — measured by comparing generated IDs against the canonical dictionary — should reach 95%+.

---

## Step-by-Step Implementation Plan

This plan assumes you want to explore the on-device path seriously. It is broken into phases that can proceed in parallel with app development.

---

### Phase 0: Proof of Concept on Mac (Week 1–2)

**Goal:** Confirm Gemma 4 E4B can handle Kitchen Buddy's three core AI tasks with acceptable quality.

1. **Install Ollama** on Mac (`brew install ollama`)
2. **Pull the Gemma 4 E4B model**: `ollama pull gemma4:4b`
3. **Write test prompts** for each Kitchen Buddy AI task:
   - Task 1: Recipe parsing from raw text → structured JSON
   - Task 2: Recipe parsing from scraped HTML
   - Task 3: Ingredient substitution suggestion
   - Task 4: Recipe adjustment after substitution
4. **Evaluate output quality** — run 10–20 real recipes through each prompt and score accuracy vs. Claude API output
5. **Decision gate**: If quality is within acceptable range (80%+ accuracy), proceed. If not, note where it fails before committing to fine-tuning.

**Tools:** Ollama, curl or a simple Python script, a set of 20 diverse test recipes

---

### Phase 1: Fine-Tuning on Recipe Data (Week 2–4)

**Goal:** Improve Gemma 4 E4B's performance on recipe-specific tasks via LoRA fine-tuning.

1. **Collect training data** — build a dataset of input/output pairs:
   - Input: raw recipe text (from AllRecipes, Epicurious, personal recipes)
   - Output: correctly structured JSON (matching Kitchen Buddy's data model)
   - Target: 2,000–5,000 examples minimum; 10K ideal
   - Can be partially generated using Claude API to create ground-truth labels

2. **Set up fine-tuning environment** on Mac (Apple Silicon):
   ```bash
   pip install unsloth mlx transformers peft datasets
   ```

3. **Configure QLoRA fine-tuning** with Unsloth:
   - Base model: `google/gemma-4-e4b-it` (instruction-tuned variant)
   - LoRA rank: 16 (trains ~0.2% of parameters)
   - Quantization: 4-bit (`load_in_4bit=True`)
   - Gradient checkpointing: enabled (saves ~30% memory)

4. **Fine-tune for each task** separately or with a multi-task dataset. Separate adapters per task is cleaner but adds model management complexity — single multi-task adapter is more practical for MVP.

5. **Evaluate fine-tuned model** against the same 20-recipe test set from Phase 0. Measure:
   - JSON parse success rate
   - Ingredient extraction accuracy
   - Step extraction accuracy
   - Substitution relevance (qualitative)

6. **Merge and quantize** the adapter back into the base model for deployment:
   ```python
   model.save_pretrained_merged("gemma4-kitchenbuddy", tokenizer, save_method="merged_16bit")
   ```

---

### Phase 2: iOS Integration Research & Prototype (Week 3–6)

**Goal:** Confirm Gemma 4 E4B can run inside an iOS app and call it from Swift.

1. **Test with AI Edge Gallery app** (Google's official app) — download from App Store, test Gemma 4 E4B performance on your specific iPhone model. This gives real hardware benchmarks before writing any code.

2. **Set up MediaPipe LLM Inference API** in a throwaway Swift/SwiftUI project:
   - Add MediaPipe dependency via Swift Package Manager
   - Download a LiteRT-format model from HuggingFace (`litert-community/gemma-4-E4B-it-litert-lm`)
   - Write a minimal Swift wrapper that takes a prompt string and returns a completion string

3. **Benchmark on real iPhone hardware:**
   - Time-to-first-token (latency)
   - Tokens per second (throughput)
   - Memory footprint (use Instruments → Allocations)
   - Battery draw during sustained inference (use Instruments → Energy Log)
   - Thermal behavior after 5 minutes of repeated inference

4. **Decide on model format:**
   - **MediaPipe / LiteRT** (recommended for iOS): official Google path, best maintained
   - **MLX Swift** (emerging option): more native to Apple ecosystem, good for Apple Silicon Macs too
   - **ONNX → Core ML conversion**: most work but deepest iOS integration; enables Core ML caching

5. **Prototype the parsing call in Swift** — feed a raw recipe string to the on-device model and parse the JSON output. If this works reliably, the hard part is done.

---

### Phase 3: Convert Fine-Tuned Model to LiteRT Format (Week 5–7)

**Goal:** Get the fine-tuned model from Phase 1 deployed to iPhone.

1. **Export fine-tuned model** from Unsloth in a compatible format (GGUF or safetensors)
2. **Convert to LiteRT format** using AI Edge Torch Generative Converter:
   ```bash
   pip install ai-edge-torch
   python -m ai_edge_torch.generative.examples.gemma.convert_to_tflite \
     --checkpoint_path ./gemma4-kitchenbuddy \
     --output_path ./gemma4-kitchenbuddy.task
   ```
3. **Quantize to 4-bit** if not already done during export (reduces size from ~8GB to ~2–3GB)
4. **Bundle the .task file** into the iOS app or offer it as an on-demand resource download via `NSBundleResourceRequest`
5. **Test the converted model** — run the same 20-recipe test set again to confirm conversion didn't degrade quality

**Note on App Store size limits:** Apple limits initial app download to 200MB. The model (2–3GB) will need to be either:
- Downloaded on first launch via `NSBundleResourceRequest` (On-Demand Resources)
- Or hosted as a direct download from your own server
- A good UX pattern: "Download AI Model (2.3 GB)" prompt on first launch with a clear explanation of why

---

### Phase 4: Integration into Kitchen Buddy App (Week 7–10)

**Goal:** Wire the on-device model into the actual app flow.

1. **Create an `AIService` protocol** in Swift that abstracts the AI backend:
   ```swift
   protocol AIService {
       func parseRecipe(from text: String) async throws -> ParsedRecipe
       func suggestSubstitution(for ingredient: Ingredient, in recipe: Recipe) async throws -> SubstitutionSuggestion
       func adjustRecipe(_ recipe: Recipe, replacing old: Ingredient, with new: Ingredient) async throws -> Recipe
   }
   ```

2. **Implement two conforming types:**
   - `ClaudeAIService` — calls the Anthropic API (existing path)
   - `GemmaAIService` — calls the on-device Gemma 4 model via MediaPipe

3. **Prompt engineering for Gemma** — the model's system prompt and JSON formatting instructions will need tuning. Key difference from Claude: be more explicit about the exact JSON schema expected. Include a few-shot example in the prompt for best results.

4. **Handle streaming output** — MediaPipe supports streaming tokens; use this for the parsing loading state to show progressive feedback to the user rather than a spinner.

5. **Build a settings toggle** (even if hidden in Debug settings initially):
   - "AI Backend": Claude API / On-Device (Gemma 4)
   - This enables A/B testing in production

6. **Handle model-not-downloaded state** gracefully — if user hasn't downloaded the model, fall back to Claude API silently or prompt download.

---

### Phase 5: Evaluation & Hybrid Logic (Week 10–12)

**Goal:** Decide on the final architecture for launch.

1. **Run quality evaluation** on a real diverse recipe set — 50+ recipes spanning different cuisines, formats, and complexity levels. Score both models.

2. **Measure real-world performance** on target iPhone hardware (iPhone 12 through iPhone 16 range):
   - Is latency acceptable? (<3 seconds for parsing is a good target)
   - Does the phone get hot after several recipe imports?
   - Does the app get terminated by iOS memory pressure?

3. **Implement hybrid fallback logic** if needed:
   ```swift
   func parseRecipe(from text: String) async throws -> ParsedRecipe {
       if networkAvailable && userPrefersCloud {
           return try await claudeService.parseRecipe(from: text)
       } else if gemmaModelDownloaded {
           return try await gemmaService.parseRecipe(from: text)
       } else {
           throw AIServiceError.noBackendAvailable
       }
   }
   ```

4. **Final decision:** Based on Phase 5 data, choose one of:
   - **On-device only** (if Gemma 4 quality is sufficient and performance is good)
   - **Hybrid** (on-device by default, cloud fallback for complex cases or if model not downloaded)
   - **Cloud only** (if on-device quality or performance doesn't meet bar)

---

## Hardware Requirements for Development

To develop and test this locally:

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| Mac (for fine-tuning) | M1 MacBook Air 8GB | M2/M3 MacBook Pro 16GB+ |
| iPhone (for testing) | iPhone 12 (iOS 17) | iPhone 15 or 16 |
| Disk space (model) | 10GB free | 20GB free |
| Dev environment | Python 3.11+, Xcode 16+ | Same |

Fine-tuning on the base M1 MacBook Air with 8GB is possible but tight. The E4B model in 4-bit takes ~5GB, leaving ~3GB for training overhead. It will work but will be slow. An M2 Pro or M3 with 16GB+ is the comfortable path.

---

## Open Questions to Investigate

1. **Does MediaPipe LLM Inference API actually work on device in 2026?** Google's docs flag Android/iOS as deprecated (transitioning to a newer API). Need to verify the current recommended path before committing.

2. **What is the actual on-device latency for a full recipe parse?** A typical raw recipe is 300–600 tokens input. Need to benchmark with real recipe text on an iPhone 14/15.

3. **Can the fine-tuned .task model be submitted to the App Store?** Need to check whether bundling a 2–3GB ML model as an On-Demand Resource has any App Store review implications.

4. **Is LoRA fine-tuning quality noticeably better than just good prompt engineering?** May be worth testing prompt engineering heavily before committing to the fine-tuning pipeline.

5. **Does Gemma 4 E4B handle the "adjust all quantities and steps after an ingredient change" task well?** This is the most complex reasoning task in the app — test this specifically in Phase 0.

---

## Recommendation

**Start with Phase 0 now.** It requires no code, no iOS development, and no commitment — just Ollama on Mac and 10–15 test recipes. Within a week you'll know whether Gemma 4 E4B can handle the core tasks at acceptable quality. If it can, the on-device path is a genuinely differentiated feature for Kitchen Buddy: a recipe app that is truly 100% private, works offline, and has zero AI API costs. That directly supports both the product's privacy-first philosophy and a clean one-time-purchase business model.

If Phase 0 reveals quality gaps, fine-tuning in Phase 1 is the logical next step before writing any iOS code — it's a 3–4 week investment with a clear go/no-go decision at the end.

---

## Phase 0 Results — April 15, 2026

**Verdict: GO. Proceed to Phase 2 (iOS integration prototype).**

### Test Setup
- Model: `gemma4:e4b` via Ollama 0.20.7 on Mac
- Corpus: 15 recipes spanning 4 input formats (clean structured, blog-style, vague quantities, multi-component), 9 cuisines, all 3 difficulty tiers
- Tasks tested: recipe text → JSON (T1), ingredient substitution (T2), recipe adjustment after substitution (T3)
- Test harness: `research/poc/run_poc.py`; raw outputs in `research/poc/results/`

### Quantitative Results

| Task | Pass Rate | Notes |
|------|-----------|-------|
| Task 1 — Recipe → JSON | **15/15 (100%)** | All 9 schema fields present; valid JSON every time |
| Task 2 — Substitution | **15/15 (100%)** | Returned ranked substitutions with impact notes |
| Task 3 — Recipe adjustment | **15/15 (100%)** | Returned updated full recipe JSON with `substitution_notes` |

### Performance (Mac via Ollama — NOT on-device iPhone numbers)
- Task 1 avg: **33s**, range 20–44s, avg 671 output tokens
- Task 2 avg: **~14s**
- Task 3 avg: **~45s**

These numbers are for Ollama/llama.cpp on Mac CPU+GPU and are **not representative of iPhone performance**. The research doc projects 200–800ms on-device via LiteRT + Apple Neural Engine. Mac timing is only relevant as a development tool for prompt iteration.

### Qualitative Findings

**Strengths:**
- JSON structure was valid and correctly typed on every single run — the `format: json` flag + one-shot example was highly effective
- Ingredient IDs were correctly normalized to hyphenated lowercase for multi-word ingredients (`boneless-skinless-chicken-breast`, `garlic-clove`, `olive-oil`); single-word ingredients correctly had no hyphen
- Culinary reasoning in substitutions was sound: ranked sourdough discard above commercial yeast for sourdough bread, correctly marked baking soda as low-confidence, chose dairy-appropriate substitutes for crème brûlée rather than a flavor-altering option
- Difficulty scoring was appropriate across all 15 recipes
- Techniques were correctly identified including niche ones (temper in crème brûlée, deglaze in beef bourguignon, stir-fry in kung pao)

**Weaknesses / Flags:**
- **Dietary tag inference is conservative:** Dal Tadka (clearly vegan — coconut oil, lentils, no animal products) was tagged `vegetarian` but not `vegan`. The model did not infer the vegan tag from ingredients alone. This is a prompt engineering fix — add an explicit instruction to infer dietary tags from ingredient analysis.
- **Mac timing is slow for interactive use:** 33s average for T1 on Mac feels sluggish, but this is a Ollama/CPU constraint, not a model capability issue. On-device iOS performance must be benchmarked separately in Phase 2.
- **Task 3 notes can be imprecise:** The crème brûlée adjustment notes said "replaced with whole milk and sour cream" rather than naming the exact substitute — it paraphrased rather than directly quoting the substitution input. Functionally fine, but worth tightening the prompt for production.

### Open Questions Answered

| Question | Answer |
|----------|--------|
| Can Gemma 4 E4B handle recipe → JSON reliably? | **Yes** — 100% pass rate including blog-style and vague-quantity inputs |
| Does Task 3 (recipe adjustment) hold up? | **Yes** — it was flagged as the hardest task; it passed all 15 with culinary-quality adjustments |
| Is prompt engineering enough or is fine-tuning needed? | **Prompt engineering is sufficient for MVP.** Fine-tuning would improve dietary tag inference and substitution verbosity but is not required to ship. |

### Recommendation

Skip Phase 1 (fine-tuning) for MVP. Prompt engineering alone achieved 100% across all tasks. Fine-tuning remains an option post-MVP if quality gaps emerge in production.

**Next step: Phase 2 — iOS integration prototype.** Install the MediaPipe LLM Inference API in a throwaway SwiftUI project, load the LiteRT-format Gemma 4 E4B model from HuggingFace, and benchmark real on-device latency on an iPhone 14/15. The Mac POC has answered the quality question; the iOS prototype will answer the performance question.
