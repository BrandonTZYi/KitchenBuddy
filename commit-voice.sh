#!/bin/bash
set -e
INNER="/Users/brandon/projects/kitchen-buddy/KitchenBuddy/Kitchen Buddy"
git -C "$INNER" checkout -b feature/voice 2>/dev/null || git -C "$INNER" checkout feature/voice
git -C "$INNER" add "Kitchen Buddy/Services/Voice/VoiceCommandService.swift" \
    "Kitchen Buddy/Views/Cooking/CookingModeView.swift" \
    "Kitchen Buddy.xcodeproj/project.pbxproj"
git -C "$INNER" commit -m "$(cat <<'EOF'
feat: add hands-free voice commands (next/back/repeat) in CookingModeView

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
EOF
)"
