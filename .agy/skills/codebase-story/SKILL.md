---
name: codebase-story
description: Explain the entire repository as a clear, chapter-by-chapter story from entry point to data flow.
---

# Skill: codebase-story

When invoked, read the repository structure and explain the codebase as a cohesive story rather than a dry file listing:

1. **Prologue (The Problem):** What this project exists to solve in 2-3 sentences.
2. **Cast of Characters (Core Modules):** Map the key folders, classes, and adapters as roles in the system.
3. **Chapter-by-Chapter Flow:** Trace one real end-to-end request/execution path from user input to final output, naming exact files and functions along the way.
4. **Plot Twists (Hardening & Edge Cases):** Call out fallbacks, guardrails, and Windows/local quirks that prevent failures.
5. **Epilogue (Where to Extend Next):** Point out the 2-3 places a developer edits when adding a new feature.

Keep paragraphs concise and output a Mermaid or ASCII flow diagram for the main path.
