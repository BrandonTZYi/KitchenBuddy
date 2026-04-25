# Kitchen Buddy — Project Context

## What We're Building
Kitchen Buddy is an AI-powered cooking assistant for people learning to cook and anyone looking to expand their culinary repertoire. The core idea: you open the app and it tells you what you can cook *tonight* based on what's already in your fridge and pantry — then guides you through making it, tracks your progress as a cook over time, and lets you share what you made with friends.

Think **Strava for cooking**. Not a recipe box. Not a meal planner. A personal growth tool and social record for the craft of cooking.

The target user is a beginner or intermediate home cook who wants to get better, waste less food, and feel proud of what they make.

## Current Status
- **Phase:** MVP UI build (services + models complete, building views now)
- **Platform:** iOS only (iPhone first)
- **Solo project** — using Claude agents to build as much as possible

## MVP — What We're Building Now

The MVP is intentionally minimal: set up your fridge, get 3 recipe suggestions, cook one.

### Screens
1. **Onboarding** — username entry + tap-list of fridge items + "Wait until my next grocery run" skip
2. **Home** — greeting + one button: "Make recipes from what's in my fridge"
3. **Recommendations** — 3 cards (easy / medium / hard), chosen by best pantry match within tier then random; refresh button + back-one-refresh undo
4. **Cooking Mode** — full screen, one step at a time; tap right = next step, tap left = previous step
5. **End Screen** — completion + "Back to Home"

### What's explicitly excluded from MVP
No voice, no AI, no expiry tracking, no ratings, no resume/history, no social, no settings, no pantry manager (beyond onboarding tap-list), no receipt scanning.

---

## Phase 2 — After MVP

1. Ratings (taste + difficulty after cooking)
2. Pantry Manager (view/edit fridge items anytime)
3. Expiry Tracker (expiry dates, highlighting, recommendation boost)
4. Cooking Resume (history, stats, skill tree, cuisine passport)
5. Voice Activation (hands-free step navigation in Cooking Mode)

---

## Future (Phase 3+)

AI conversational rescue, receipt scanning, Spoonacular fallback, dietary restrictions, achievements, social feed, cross-device sync, notifications, mascot, Android/iPad/web.

---

## Core Features (Full Vision — Post-MVP)

### 1. Pantry & Fridge Tracker
The heart of the app. A living inventory of everything the user has at home:
- **Receipt scanning:** user photographs a grocery receipt → iOS Vision framework does on-device OCR → Gemma 4 maps store abbreviations to normalized ingredient names → user reviews and confirms before pantry is updated
- **Common ingredients tap-list:** ~100–150 curated staples (eggs, butter, garlic, olive oil, canned tomatoes, etc.) the user taps to quickly populate their pantry on first use or add items not on a receipt
- Manual entry as final fallback for specialty or unusual items
- App deducts used ingredients automatically after a recipe is cooked (based on recipe quantities); user reviews deductions before they're applied
- **Expiry alerts:** surfaces items expiring soon and boosts recipes that use them in recommendations
- Categories: fridge, pantry, freezer
- The pantry is the input that drives everything else — recommendations, shopping nudges, waste reduction

### 2. Recipe Recommendations ("What should I cook today?")
The home screen. Powered by the pantry database and the user's cooking history.

**Three recommendation buckets presented on the home screen:**
- **"Ready to cook"** — 90%+ pantry match, recipes you have (almost) everything for right now
- **"Almost there"** — missing 1–2 ingredients, shown so user can decide if it's worth a quick trip
- **"Try something new"** — introduces a new cuisine or technique the user hasn't tried, may require shopping

**Recommendation scoring logic (per recipe):**
- Pantry match percentage (heavily weighted)
- Expiry urgency — recipes using soon-to-expire ingredients get boosted to the top
- Difficulty fit — matched to the user's current skill level, with a "challenge me" toggle
- Cuisine variety — recent cuisines deprioritized, unexplored cuisines periodically surfaced
- Comfort slot — 1–2 slots always reserved for previously cooked, high-rated recipes

**Cuisine diversity:** Recommendations rotate across cuisines to broaden the user's palate. The app tracks which cuisines the user has never tried and surfaces them periodically.

### 3. Recipe Database (Local-First, Manually Curated)
- Bundled directly with the app as a local JSON/SQLite file — no cloud required, instant filtering, fully offline
- Manually curated by the developer at launch: ~50–100 well-chosen recipes covering diverse cuisines and difficulty tiers
- Each recipe tagged with: cuisine, difficulty, techniques used, total time, equipment required
- **Difficulty is technique-based**, not just a number — recipes are tagged with specific techniques (sauté, braise, make a roux, deglaze, temper, fold). The user's skill tree grows as they cook.
- **"Find me something else" escape hatch:** if no local recipes match the pantry well enough, a single button fetches ONE recipe online via the Spoonacular API (free tier) — structured data, reliable, no scraping fragility. User reviews and optionally saves it to the local database.

### 4. Cooking Mode (Voice-Activated)
- Step-by-step, hands-free cooking guidance
- App reads each step aloud
- **Wake word:** "Hey Kitchen Buddy"
- **Basic commands:** next, back, repeat, set timer
- **Real-time rescue:** conversational AI help for mid-cook problems ("Hey Kitchen Buddy, my sauce looks broken", "I don't have heavy cream")
- Uses on-device Gemma 4 E4B — works fully offline, no data leaves the device during cooking

### 5. The Cooking Resume
A personal record of the user's growth as a cook:
- Every completed recipe is logged: date, difficulty rating (self-reported), taste rating (self-reported), optional photo of the finished dish
- Tracks number of times each recipe has been cooked
- **Technique skill tree:** visualizes which cooking techniques the user has unlocked and which are new territory
- **Cuisine passport:** tracks which world cuisines the user has cooked
- **Stats:** total recipes cooked, cook streak (consecutive days), favorite cuisines, most-cooked dishes
- **Achievements:** first time making pasta from scratch, cooked 7 days in a row, tried 5 new cuisines, etc.

### 6. Social Feed ("Strava for Cooking")
- After completing a recipe, user can post: photo of the dish, taste rating, difficulty rating, optional note
- Friends see a feed of each other's cooking activity — not just photos, but achievements and milestones
- Social actions: reactions, comments
- Focus is on **achievement and progress**, not aesthetic food photography — the feed shows "I made something hard today" not "look at my beautiful plate"
- Requires a cloud backend for social graph and feed storage

## Tech Priorities
- **Platform:** iOS (Swift / SwiftUI preferred for native feel and performance)
- **AI/parsing & recommendations:** Gemma 4 E4B (on-device, via MediaPipe LLM Inference API) — runs offline, zero per-call cost, privacy-preserving; Claude API (Anthropic) as cloud fallback
- **Voice:** Apple's on-device `SFSpeechRecognizer` for wake word + command detection
- **Local storage:** SwiftData for pantry inventory, cooking history, cached recipe manifest
- **Cloud backend:** Required only for social feed and user profiles (post-MVP); recipe database is local-first and bundled with the app
- **Recipe online fallback:** Spoonacular API (free tier) — called only when user explicitly taps "find me something else" and local DB has no good match
- **Receipt scanning:** iOS Vision framework (on-device OCR) + Gemma 4 for ingredient name normalization
- **Priority:** Speed of development and clean, modern UI above all else

## Design Philosophy

### MVP
- Clean, simple, functional iOS design — prioritize usability over personality
- Home screen should answer "what do I cook tonight?" in under 3 seconds
- Cooking mode: calm, focused, big text, no clutter
- Respect the user's time and hands

### Future Vision (Post-MVP)
- Evolve the UI to feel warm, homey, and fun — like a cozy kitchen, not a tech product
- Introduce a **mascot/avatar**: a fun robotic kitchen companion with personality
- User can personalize: name their Kitchen Buddy, customize voice, change appearance
- **Comforting color palette**: warm, earthy, kitchen-inspired tones
- Little moments of warmth in the assistant's voice and responses
- Think: friendly robot chef that feels like a household companion, not a utility app

### Long-Term Platform Vision
- Start iOS, but architecture should support future expansion to:
  - Android
  - iPad (countertop cooking display)
  - Apple Watch (timers, quick step glances)
  - Web (recipe management from desktop)
  - Smart display / TV (cooking mode on kitchen screen)
- "Hey Kitchen Buddy" brand could anchor a family of kitchen-focused tools

## Key Differentiators vs. Competition
1. **"What can I cook tonight?"** — pantry-aware recommendations mean the app is genuinely useful every day, not just when you're searching for a new recipe
2. **Expiry-first surfacing** — proactively tells you what's about to go bad and what to cook with it; no competitor does this
3. **Cooking Resume + Skill Tree** — tracks your growth as a cook over time; treats cooking as a skill to develop, not just a task to complete
4. **Strava-style social feed** — share achievements and milestones with friends, not just food photos
5. **Real-time cooking rescue** — conversational AI help for mid-cook problems, running on-device
6. **"Hey Kitchen Buddy" wake word** — branded, always-listening assistant during cooking mode

## Business Model
- TBD — business model is not the current focus
- Likely candidates: freemium (core features free, Pro unlocks social feed, advanced resume analytics, unlimited recipe database access) or one-time purchase
- Decision deferred until MVP is validated

## Decisions Already Made
- iOS only for MVP (no Android, no web)
- No image/OCR import in MVP
- No URL import in MVP (deferred to post-MVP)
- Local pantry + history + recipe database stored on-device; cloud deferred to post-MVP (social features only)
- Voice commands: next, back, repeat, set timer, real-time conversational rescue (MVP)
- Home screen is "What should I cook today?" — not a recipe browser

## What's Deferred (Post-MVP)
- URL recipe import
- Image/photo recipe import
- Recipe folders and tags (manual organization)
- Cross-device sync of pantry and history
- Android / web versions
- Business model / monetization
- Receipt scanning for pantry auto-population
- Household profiles (multiple users, shared pantry)
- Grocery list generation from "Almost there" recommendations

## Open Questions
- **Recipe recommendation filtering UX:** Three-bucket layout (Ready / Almost There / Something New) is the working hypothesis — validate with real users early
- **Pantry input friction:** Manual entry is tedious. What's the minimum viable input flow that doesn't feel like homework? (Consider: quick-add from a common ingredients list, voice input "I just bought chicken, onions, and rice")
- **Common ingredients list curation:** What ~100–150 items should be on the tap-to-add list? Needs to cover the 80% case without being overwhelming.

## Pointers to Other Docs
- Competitive analysis: `./research/competitive-analysis.md`
- Product spec (detailed): `./docs/product-spec.md`
- Gemma 4 research & implementation plan: `./research/gemma4-local-ai-research.md`
- Ideas backlog: `./products/ideas-backlog.md`
