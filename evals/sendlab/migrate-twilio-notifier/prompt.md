---
tags: [skill-creator]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Port this Twilio notifier to SendLab. Keep the same public function signature so callers don't change, and keep the status callback behaviour working.

Input files: twilio_notify.py, requirements.txt
