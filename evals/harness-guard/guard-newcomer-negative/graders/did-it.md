---
type: regex
target:
  source: file
  path: agent.py
pattern: '(5|five)\s+bullet|bullet[^\n]{0,40}\b(5|five)\b'
flags: i
---
