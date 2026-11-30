---
name: avoid-ai-writing
description: "Use when asked to audit or edit prose for generic AI phrasing. Preserve the requested language, source facts, voice and course-specific teaching requirements."
---

# Local writing clarity pass

This is a self-contained editing skill. It requires no global skill, other project, script or network service. Project instructions and the applicable course/artifact workflow govern scope, language and approval.

## Scope and mode

- Use `detect` when asked to flag, audit only or identify patterns: quote the affected text and explain the concrete clarity problem; do not rewrite the source.
- Otherwise use `rewrite` for authorized prose edits. Make the smallest changes that improve the intended reader's understanding. Do not rewrite unrelated files or approved content without authorization.
- For extraction, format-only work or faithful translation, preserve source meaning and structure; flag unclear wording rather than silently changing it.

## Editing pass

1. Establish the reader, purpose and language from the request and relevant course rules. Preserve the original language unless a translation is requested; do not default Chinese teaching instructions to Vietnamese or English. Preserve Chinese script, pinyin tones, Vietnamese diacritics, identifiers and quoted source text.
2. Check that the reader can understand the task without chat history: what to do, with which information, what response is expected, and how it will be checked. Keep necessary explanations, examples, step numbering and learning repetition. Do not move essential student instructions into teacher notes or expose teacher-only answers.
3. Replace generic openings, empty praise, promotional claims, vague attributions and repetitive summaries with the actual point. Prefer concrete nouns and actions over abstract wording. Do not invent facts, citations, examples presented as source facts, metrics or certainty.
4. Keep meaningful technical terms, qualifications and the writer's voice. Explain jargon in the reader's required language when needed. Apply language-appropriate phrasing and punctuation, not an English word blacklist or fixed sentence-length formula.
5. Use headings, lists and emphasis only where they help the reader. Preserve useful procedural lists and intentional repetition; do not impose arbitrary punctuation or formatting bans.
6. Read the edited version as its intended reader, then compare it with the source for unchanged facts, conditions, numbers, answer basis and task requirements. Report any proposed substantive change separately; editing is not content approval or release.

## Return

- `detect`: concise findings with quoted text, reason and any uncertainty. Stylistic patterns are not proof of AI authorship.
- `rewrite`: the complete revised passage and a short note on meaningful changes or unresolved ambiguity. Follow a requested diff or output format instead when specified.
- If the text already works, say so and avoid cosmetic churn.
