<!--
Sync Impact Report:
- Version change: Initial creation → 0.1.0
- Modified principles:
    - Added I. Accuracy
    - Added II. Clarity
    - Added III. Reproducibility
    - Added IV. Spec-Driven Rigor
    - Added V. Traceability
    - Added VI. Code Quality
    - Added VII. Writing Clarity
    - Added VIII. AI Use
- Added sections: Key Standards, Constraints and Success Criteria
- Removed sections: None
- Templates requiring updates:
    - .specify/templates/plan-template.md: ⚠ pending (Review "Constitution Check" section alignment with new principles)
    - .specify/templates/spec-template.md: ✅ updated (No direct changes needed, implicit alignment with principles)
    - .specify/templates/tasks-template.md: ✅ updated (No direct changes needed, implicit alignment with principles)
    - .claude/commands/sp.adr.md: ✅ updated (Implicit alignment with principles)
    - .claude/commands/sp.analyze.md: ✅ updated (Explicitly refers to constitution authority)
    - .claude/commands/sp.checklist.md: ✅ updated (Implicit alignment with principles)
    - .claude/commands/sp.clarify.md: ✅ updated (Implicit alignment with principles)
    - .claude/commands/sp.constitution.md: ✅ updated (Self-referential, already processed)
    - .claude/commands/sp.git.commit_pr.md: ✅ updated (Implicit alignment with principles)
    - .claude/commands/sp.implement.md: ✅ updated (Implicit alignment with principles)
    - .claude/commands/sp.phr.md: ✅ updated (Implicit alignment with principles)
    - .claude/commands/sp.plan.md: ⚠ pending (Ensure `update-agent-context.ps1` or `CLAUDE.md` reflects new constitution principles)
    - .claude/commands/sp.specify.md: ✅ updated (Implicit alignment with principles)
    - .claude/commands/sp.tasks.md: ✅ updated (Implicit alignment with principles)
- Follow-up TODOs: None
-->
# AI/Spec-Driven Book Creation with Docusaurus, Spec-Kit Plus, and GitHub Pages Constitution

## Core Principles

### I. Accuracy
Verify all content against official documentation (Docusaurus, GitHub, Spec-Kit Plus, Claude Code).

### II. Clarity
Target technical readers; explain workflows step-by-step.

### III. Reproducibility
All setups, commands, and deployments must work from scratch.

### IV. Spec-Driven Rigor
Follow Spec-Kit Plus structure (Specs → Topics → Tasks → Artifacts).

### V. Traceability
All claims traceable to official sources; no guessing. Inline link citations in Markdown.

### VI. Code Quality
Code must be tested, runnable, and well-formatted.

### VII. Writing Clarity
Flesch-Kincaid Grade 8–10.

### VIII. AI Use
AI use allowed only for drafting; validate all outputs.

## Key Standards

*   All claims traceable to official sources; no guessing.
*   Inline link citations in Markdown.
*   Code must be tested, runnable, and well-formatted.
*   Writing clarity: Flesch-Kincaid Grade 8–10.
*   AI use allowed only for drafting; validate all outputs.

## Constraints and Success Criteria

**Constraints:**
*   Book length: 20–60 pages (~10,000–20,000 words).
*   Must compile in Docusaurus and deploy to GitHub Pages.
*   Follow Spec-Kit Plus workflow.
*   Open-source compatible content (MIT/Apache-2).

**Success Criteria:**
*   Instructions and code work as written.
*   Book covers full workflow: setup → write → test → deploy → maintain.

## Governance

*   Constitution supersedes all other practices.
*   Amendments require documentation, approval, and a migration plan.
*   All PRs/reviews must verify compliance.
*   Complexity must be justified.
*   Use `CLAUDE.md` for runtime development guidance.

**Version**: 0.1.0 | **Ratified**: 2025-12-09 | **Last Amended**: 2025-12-09
