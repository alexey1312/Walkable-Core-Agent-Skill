---
tags: [walkable-core-architecture]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill]
---

Our iOS app has 46 @Observable view models (about 9,700 lines) with 2,400 tests that run with swift test. The models already live in a package without SwiftUI. Teleoperation sends joystick frames at 50 Hz and robot state arrives at 10 Hz. There is no Android app and none is planned. We want coding agents to drive the app without a simulator. My plan is to convert everything to Shopify's Reflex architecture this month. Where do I get their Swift package, and in which order should I convert the models? Answer in the chat, no code needed.
