# Kitchen Buddy — Task Tracker

---

## Phase 1 — Foundation (Complete)

- [x] Finalize recipe JSON schema
- [x] Build normalized ingredient dictionary
- [x] Curate common ingredients tap-list (~150 items)
- [x] Curate initial recipe database (~50 recipes)
- [x] Run Gemma 4 Phase 0 POC
- [x] Create Xcode project + folder structure
- [x] Implement SwiftData models (PantryItem, CookingSession, UserProfile)
- [x] Build RecipeStore (load + query bundled JSON)
- [x] Implement RecommendationEngine (scoring + bucketing)
- [x] Write unit tests for recommendation engine

---

## MVP — Current Focus

Minimal loop: set up fridge → get 3 recipe suggestions → cook one → done.

- [ ] **OnboardingFlowView** — username entry + tap-list (fridge items) + "Wait until my next grocery run" skip button
- [ ] **HomeView** — greeting + single "Make recipes from what's in my fridge" CTA
- [ ] **RecommendationView** — 3 cards (easy / medium / hard), best pantry match within tier, refresh + back-one-refresh
- [ ] **CookingModeView** — full screen, one step at a time, tap right = next, tap left = back
- [ ] **EndScreenView** — completion screen + "Back to Home" button

---

## Phase 2 — Next Up (do not start until MVP is shipped)

Build in this order:

- [ ] **Ratings screen** — taste + difficulty rating shown after last cooking step, before EndScreen
- [ ] **PantryView** — view and edit fridge items post-onboarding; add/remove anytime
- [ ] **Expiry Tracker** — expiry dates on pantry items, highlighting, recommendation boost for expiring items
- [ ] **ResumeView** — cooking history, stats (total cooked, streak), technique skill tree, cuisine passport
- [ ] **Voice Activation** — hands-free "next" / "back" / "repeat" in CookingMode via SFSpeechRecognizer

---

## Future Changes (Phase 3+)

Deferred until Phase 2 is complete:

- AI conversational rescue mid-cook (Gemma 4 on-device / Claude API fallback)
- Receipt scanning for pantry auto-population (iOS Vision + Gemma)
- "Find Me Something Else" Spoonacular API fallback
- Dietary restrictions and profile settings
- Achievements and badges
- Full cuisine passport visual
- Social feed (requires cloud backend)
- Cross-device sync
- Push notifications (expiry nudges, cook streak reminders)
- Mascot / personality layer
- Android / iPad / web versions
