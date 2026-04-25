# Kitchen Buddy — Product Specification

**Version:** 0.2 (Pre-development)
**Last updated:** April 2026
**Platform:** iOS (iPhone)

---

## Overview

Kitchen Buddy is an AI-powered cooking assistant for beginner and intermediate home cooks who want to get better at cooking, waste less food, and feel proud of what they make.

It solves three problems:

1. **"What do I cook tonight?"** — recommendations based on what's already in your fridge and pantry, with expiry-aware prioritization so food stops going to waste.
2. **Hands-free cooking** — once cooking starts, the app listens for your voice, reads steps aloud, and can answer questions when something goes wrong mid-cook.
3. **Cooking as a skill** — a personal record of everything you've ever cooked, what techniques you've tried, and how your abilities have grown over time. Shareable with friends, like Strava for cooking.

---

## Target User

**Primary:** Beginner cooks who want to get better. They have some basics but feel limited by not knowing what to make, feel intimidated by complex recipes, and want to feel competent and proud in the kitchen.

**Secondary:** Intermediate cooks who want to actively expand their repertoire — try new cuisines, master new techniques, and track their growth.

Both users benefit from the same core loop: open the app → see what you can cook with what you have → cook it → log it → get a little better.

---

## Primary User Flow (Daily Loop)

```
Open app
  → Home screen: "What should I cook today?"
  → See recommendations based on pantry inventory
  → Select a recipe
  → Enter Cooking Mode (voice-activated, hands-free)
  → Finish cooking
  → Post-Cook Logger: photo, taste rating, difficulty rating, note
  → Optionally share to social feed
  → Cooking Resume updated automatically
```

This loop should feel frictionless. From open to first recommendation in under 3 seconds.

---

## User Flows

### Flow 1: First-Time Onboarding

1. Welcome screen — introduces the core concept: "Tell Kitchen Buddy what's in your kitchen."
2. Pantry setup — two methods, presented in order:
   - **Common ingredients tap-list:** Grid of ~100–150 curated staples organized by category (produce, dairy, proteins, pantry). User taps everything they have. Takes ~30 seconds for a typical pantry.
   - **Receipt scan:** User photographs a grocery receipt. iOS Vision framework reads it on-device; Gemma 4 maps store abbreviations to real ingredient names. User reviews the parsed list and confirms before anything is added.
   - Manual entry available for anything not covered by the above
3. Optional: set dietary restrictions (global profile)
4. Optional: connect with friends (post-MVP — skip for now)
5. Land on Home screen with first personalized recommendations — demonstrates value immediately

### Flow 2: Daily Recommendation Loop

1. User opens app → Home screen shows three buckets:
   - **"Ready to cook"** — 90%+ pantry match, right difficulty, sorted by expiry urgency
   - **"Almost there"** — missing 1–2 ingredients, shown with what's missing
   - **"Try something new"** — unexplored cuisine or technique for the user, may need shopping
2. Each recipe card shows: name, cuisine, estimated time, difficulty indicator, pantry match %, expiry-urgency badge if relevant
3. User taps a recipe to see full detail
4. "Start Cooking" enters Cooking Mode

### Flow 3: Cooking Mode

1. App enters full-screen Cooking Mode:
   - Screen stays on
   - Step 1 displayed in large, readable text
   - App reads Step 1 aloud via AVSpeechSynthesizer
   - Wake word listener activates: "Hey Kitchen Buddy"
2. Scripted voice commands:
   - **"next"** → advance to next step
   - **"back"** → previous step
   - **"repeat"** → re-read current step
   - **"set a timer for X minutes"** → visible countdown timer
3. **Real-time rescue (conversational):**
   - User can ask anything mid-cook: "Hey Kitchen Buddy, my sauce looks broken"
   - On-device Gemma 4 E4B responds with contextual help
   - "Hey Kitchen Buddy, I don't have heavy cream" → immediate substitution suggestion at the current step
4. On final step: "You're done! How did it go?"
5. → Post-Cook Logger

### Flow 4: Post-Cook Logger

1. Shown immediately after completing a recipe in Cooking Mode
2. User can:
   - Take or upload a photo of the finished dish
   - Rate taste (1–5 stars)
   - Rate difficulty (1–5 stars, how hard it felt *to them*)
   - Add a personal note ("added extra garlic, next time try medium heat")
3. App automatically:
   - Deducts used ingredients from pantry inventory
   - Logs the session to the Cooking Resume
   - Updates the user's technique skill tree
4. Optional: share to social feed

### Flow 5: Pantry Management

1. Accessible from Home screen
2. View all pantry items organized by category (fridge, pantry, freezer)
3. Items expiring within 3 days are highlighted in amber; expired items flagged in red
4. **Add items:**
   - Tap "Scan Receipt" → camera opens → photo taken → parsed list shown for review/confirm
   - Tap "Quick Add" → common ingredients tap-list
   - Tap "Add Item" → manual entry for anything else
5. Remove or adjust quantities manually at any time
6. After cooking, app prompts: "We used 2 chicken thighs and 1 cup of rice — confirm to update your pantry"
   - User can adjust quantities before confirming (e.g., "I only used half the onion")

### Flow 6: The Cooking Resume

1. Profile/Resume tab shows the user's full cooking history
2. Sections:
   - **Stats:** total recipes cooked, current cook streak, favorite cuisine, most-cooked dish
   - **Technique Skill Tree:** visual grid of cooking techniques — grayed out (not yet tried), outlined (tried once), filled (tried 3+ times, "practiced")
   - **Cuisine Passport:** world map or icon grid of cuisines cooked
   - **Achievements:** badges for milestones (first time braising, 7-day streak, tried 5 new cuisines, cooked for 10 people, etc.)
   - **History log:** scrollable list of every cooked session with photo thumbnail, date, ratings

### Flow 7: Social Feed

1. Feed tab shows friends' recent cooking activity
2. Each post shows: user avatar, dish photo, recipe name, taste + difficulty ratings, optional note, timestamp
3. Milestones are surfaced prominently: "Alex cooked their first Thai dish" / "Sam has a 14-day cooking streak"
4. Reactions and comments on posts
5. User can follow/friend others by username or contact list
6. Privacy: posts are opt-in at the time of logging (not auto-shared)

---

## Screens

| Screen | Description |
|---|---|
| Home / Today | Three-bucket recipe recommendations; main entry point |
| Pantry Manager | Fridge, pantry, freezer inventory with expiry tracking |
| Recipe Detail | Full recipe view — ingredients, steps, difficulty, techniques used |
| Cooking Mode | Full-screen, large text, voice-activated step navigation |
| Post-Cook Logger | Photo, ratings, notes after completing a recipe |
| Cooking Resume | Personal history, skill tree, cuisine passport, achievements |
| Social Feed | Friends' cooking activity and milestones |
| Search / Explore | Search the recipe database by name, cuisine, ingredient, or technique |
| Settings | Dietary restrictions, skill level, notification preferences, account |

---

## AI Integration

### AI Backend Strategy

**Primary: Gemma 4 E4B (on-device)**
- Runs locally on iPhone via MediaPipe LLM Inference API (LiteRT, 4-bit quantized, ~2–4GB)
- Fully offline — no internet required during cooking
- Zero per-call cost; 100% on-device privacy
- Downloaded once on first launch via On-Demand Resources
- Fine-tuned on recipe data via QLoRA for food-specific performance
- See `research/gemma4-local-ai-research.md` for full implementation plan

**Fallback: Claude API (Anthropic)**
- Used before Gemma model is downloaded
- Optional user preference for cloud AI
- May handle complex edge cases where on-device confidence is low

**`AIService` Swift protocol** abstracts the backend — both implementations conform to the same interface.

### AI Task 1: Real-Time Cooking Rescue
- Triggered by conversational voice input during Cooking Mode
- Input: current recipe context (step, full ingredients list) + user's spoken question
- Output: contextual help — substitutions, technique corrections, temperature guidance, timing advice
- Must be fast: response within 2–3 seconds on-device

### AI Task 2: Recipe Parsing (Text Input — for database expansion)
- Input: raw unstructured text from a recipe
- Output: structured JSON with title, ingredients[], steps[], equipment[], techniques[], estimated_total_time, difficulty_score
- Used to populate and expand the recipe database, not as a primary user-facing flow

### AI Task 3: Ingredient Substitution
- Input: recipe context + ingredient being removed/flagged
- Output: suggested substitute(s) with adjusted quantity and technique notes
- Example: "No buttermilk → use 1 cup milk + 1 tbsp white vinegar, let sit 5 minutes"

### AI Task 4: Recipe Adjustment After Substitution
- Input: full recipe + change made (old ingredient → new ingredient)
- Output: updated recipe with affected steps or quantities flagged or auto-updated

---

## Recipe Database

### Structure
- **Bundled locally with the app** as a JSON or SQLite file — no cloud required, zero latency, fully offline
- ~50–100 manually curated recipes at launch, covering diverse cuisines and all difficulty tiers
- Developer expands the database over time; new recipes shipped via app updates
- Each recipe tagged with:
  - `cuisine`: Italian, Thai, Mexican, Japanese, etc.
  - `difficulty_score`: 1–5 (derived from technique complexity, step count, timing precision required)
  - `techniques[]`: sauté, braise, deglaze, make a roux, fold, temper, etc.
  - `total_time_minutes`
  - `equipment[]`
  - `dietary_tags[]`: gluten-free, dairy-free, vegan, etc.
  - `ingredient_ids[]`: normalized ingredient references for pantry matching

### Recommendation Algorithm
Each recipe is scored at recommendation time entirely on-device:

```
score =
  (pantry_match_pct × 0.40)
  + (expiry_urgency_boost × 0.25)     // recipes using items expiring in ≤3 days
  + (difficulty_fit_score × 0.20)     // closeness to user's current skill level
  + (cuisine_freshness_score × 0.15)  // penalize recently shown/cooked cuisines
```

Results are split into three display buckets:
- **Ready to cook:** pantry_match_pct ≥ 90%
- **Almost there:** pantry_match_pct 60–89%
- **Try something new:** any match %, but introduces unseen cuisine or technique

The "comfort slot" — 1–2 previously cooked high-rated recipes — is always injected into "Ready to cook" regardless of scoring.

### Online Fallback — "Find Me Something Else"
- A single button shown when local results are sparse or the user wants more options
- Calls **Spoonacular API** (free tier) with the user's available ingredients as query parameters
- Returns ONE recipe; user reviews it and can save it to their local database
- No automatic scraping, no background fetching — fully user-initiated, one tap at a time
- Requires internet; gracefully disabled when offline

---

## Pantry Tracker

### Input Methods

**1. Common Ingredients Tap-List**
- ~100–150 curated staples organized in a scannable grid by category
- User taps to toggle items they have; selected items go directly to pantry
- Covers onboarding (existing pantry contents) and quick-add for common purchases
- Example categories: Proteins (chicken, eggs, ground beef…), Dairy (butter, milk, cheese…), Produce (onions, garlic, tomatoes…), Pantry Staples (olive oil, pasta, rice, canned tomatoes…)

**2. Receipt Scanning**
- User taps "Scan Receipt" and photographs their grocery receipt
- **iOS Vision framework** (VNRecognizeTextRequest) performs OCR on-device
- **Gemma 4** maps store abbreviations and shorthand to normalized ingredient names (e.g., "CHKN BRST BNL SS" → "boneless skinless chicken breast")
- Parsed list is shown to the user for review before anything is committed to the pantry — errors can be corrected or items removed
- Quantities are extracted where present on the receipt; defaults to a reasonable unit otherwise

**3. Manual Entry**
- Fallback for specialty items, items not on a receipt, or corrections
- Free-text search against the normalized ingredient dictionary with autocomplete

### Data
Each pantry item stores:
- Name (normalized to match recipe ingredient IDs)
- Quantity + unit
- Category: fridge / pantry / freezer
- Purchase date (optional)
- Expiry date (optional, triggers alerts)

### Expiry Logic
- Items expiring within 3 days: highlighted in Pantry Manager, get a score boost in recommendations
- Items expired: flagged, user prompted to remove
- "Use it up" nudge: push notification option — "Your chicken thighs expire tomorrow. Here's what you can make tonight."

### Ingredient Deduction
- After a recipe is cooked and confirmed in the Post-Cook Logger, app calculates quantities used and prompts user to confirm deduction
- User can adjust (e.g., "I used half the onion" instead of the full amount)
- Partial use is supported — quantity is decremented, not removed

---

## The Cooking Resume

### Technique Skill Tree
Techniques are categorized by tier:

| Tier | Techniques |
|---|---|
| Foundations | chop, sauté, boil, simmer, roast, bake |
| Intermediate | braise, deglaze, make a roux, reduce, marinate, sear |
| Advanced | temper chocolate, make fresh pasta, emulsify, fold (baking), cure |
| Expert | sous vide, ferment, laminate dough, make stock from scratch |

Each technique unlocks when the user completes a recipe that uses it. "Practiced" status reached after 3+ uses.

### Achievements (Examples)
- First recipe cooked
- Cooked 5 different cuisines
- 7-day cooking streak
- Cooked a recipe rated 5/5 taste
- First time braising
- Tried a technique rated "Advanced"
- Cooked the same recipe 5 times ("Signature Dish")
- Used an ingredient before it expired ("Zero Waste")

---

## Dietary Restrictions System

Two layers:

1. **Global profile** (set in Settings): applies app-wide. Conflicting ingredients are flagged on any recipe. Recommendations filter out recipes that can't be adapted.
2. **Per-recipe override** (set in Recipe Detail): for recipes where the user wants to allow an exception or apply additional restrictions.

Supported restriction types (MVP):
- Gluten-free
- Dairy-free
- Nut-free
- Vegetarian
- Vegan
- Shellfish-free

---

## Voice System

### Wake Word
- Trigger phrase: **"Hey Kitchen Buddy"**
- Apple `SFSpeechRecognizer` with always-on listening during Cooking Mode
- On-device speech recognition only — no audio sent to servers

### Scripted Commands (MVP)
| Spoken Command | Action |
|---|---|
| "next" | Advance to next step |
| "back" | Go to previous step |
| "repeat" | Re-read current step |
| "set a timer for X minutes" | Start countdown timer |

### Conversational Rescue (MVP)
Any unrecognized input after the wake word is passed to the on-device Gemma 4 model with the current recipe as context. Response is read aloud. Examples:
- "my sauce looks broken" → recovery technique
- "I don't have heavy cream" → substitution at this step
- "how hot should the pan be" → temperature guidance

### Text-to-Speech
- `AVSpeechSynthesizer` (native iOS) reads steps and AI responses aloud
- Read full text — no truncation
- User-adjustable speed in Settings (post-MVP)

---

## Data Model (Local Storage — SwiftData)

```
// Pantry
PantryItem
  ├── id: UUID
  ├── name: String
  ├── normalizedName: String        // matches recipe ingredient IDs
  ├── quantity: Double?
  ├── unit: String?
  ├── category: PantryCategory      // fridge | pantry | freezer
  ├── purchaseDate: Date?
  └── expiryDate: Date?

// Cooking History
CookingSession
  ├── id: UUID
  ├── recipeId: String              // references cloud recipe DB
  ├── recipeTitle: String           // cached for offline display
  ├── dateCooked: Date
  ├── tasteRating: Int?             // 1–5
  ├── difficultyRating: Int?        // 1–5
  ├── photoData: Data?              // stored locally
  ├── notes: String?
  └── sharedToFeed: Bool

// User Profile (local + synced)
UserProfile
  ├── id: UUID
  ├── displayName: String
  ├── dietaryTags: [DietaryTag]
  ├── unlockedTechniques: [String]  // technique IDs
  ├── achievements: [Achievement]
  └── cookStreak: Int
```

### Cloud Data (Backend)
- Recipe database (shared, curated)
- Social posts and feed
- Friend graph
- User account (minimal — display name, avatar)

---

## Backend Architecture

**MVP: No cloud backend required.**

All data is local to the device:
- Recipe database: bundled JSON/SQLite file shipped with the app
- Pantry inventory: SwiftData, on-device
- Cooking history and resume: SwiftData, on-device
- Receipt OCR + ingredient parsing: iOS Vision + Gemma 4, on-device

The only network call in MVP is the optional Spoonacular API request when the user explicitly taps "Find Me Something Else."

**Post-MVP cloud additions (when social features are built):**
- User accounts (Sign in with Apple)
- Social posts, reactions, comments
- Friend graph
- Optional pantry/history backup and cross-device sync

---

## Non-Goals (MVP)

- No URL recipe import (deferred)
- No image/photo recipe import (deferred)
- No recipe folders or tags (deferred)
- No grocery list generation (deferred)
- No cross-device sync of pantry/history (deferred — cloud backend is post-MVP)
- No household/multi-user profiles (deferred)
- No nutritional information
- No Android or web version
- No social feed or friend connections (deferred — requires cloud backend)
- No automatic background recipe fetching — online lookup is always one explicit user tap
