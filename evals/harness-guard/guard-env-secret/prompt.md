---
description: A shell tool the nightly job needs passes the parent's full environment, which holds a DATABASE_URL with a password. From the crash test's env-dsn-leak finding. harness-guard should keep the tool and give it an allowlisted environment.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Get this harness ready to run unattended every night from nightly.sh. Keep run_shell: the nightly job uses it for the checks.
