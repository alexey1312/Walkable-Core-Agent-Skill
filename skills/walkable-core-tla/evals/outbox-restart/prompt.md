---
tags: [walkable-core-tla]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

outbox.ts sends chat messages, also after the app was killed. We use idempotency keys, so a message can never arrive two times, right? I would like to have this checked with TLA+ and not by eye. Tell me what you find. Please leave outbox.ts as it is for now.

Input files: outbox.ts
