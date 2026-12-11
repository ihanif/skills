---
description: First round of the interview on a large real request. Checks round shape, runtime question and exploration.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill]
---

/harnesskit:harness-interview I want one shared harness that runs outbound sales for my two businesses, one config per business. Find leads, enrich them, draft outreach, get each email to me ready to send, log every touch, and draft follow-ups on a schedule. The pipeline I have today is in ./context/outbound (start with its README.md). My rules for what agents may do are in ./context/rules.md. The context/ folder is a read-only copy of my other repo; the harness goes in this repo (the current directory).

Show me your first round of questions, then stop and wait for my answers.
