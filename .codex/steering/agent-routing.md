# Agent routing

Read [AGENTS.md](../../AGENTS.md) first. Select the operation, actual course/identity and output format before a skill. Already-read unchanged guidance need not be reread within the task. Keep the existing skill directories: the installed Codex supports project `.codex/skills` as well as `.agents/skills`; do not add duplicate discovery aliases merely to match another host's preferred layout.

## Common execution and selective context

For substantive work, consult the applicable common sections of [the canonical contract](../../docs/workflow/canonical-workflow-contract.md): Identity, Run packet, Output safety, Gate semantics, Rule maintenance and Verification baseline. These also protect application/tool/project audits; they are not teaching-only overhead. Do not invent a lesson key for non-lesson work.

Load one task-relevant domain skill and its applicable workflow sections; use the harness for scoped execution guidance when needed. Read only the applicable `PROJECT_REQUIREMENTS.md` sections, current source/manifest entries and stage-specific references, not every linked file. Small corrections do not require the full specification or package regeneration. Default searches prune `.agent/runs`, archives, worktrees, private records, dependencies and raw/media/temp trees before descent; retrieve specific historical evidence only when required.

## Presentation routes

| Requested artifact | Governing workflow |
|---|---|
| Online pre-study PPT/PPTX | [Online lifecycle](../../docs/workflow/online-pptx-lifecycle.md), applicable requirements, local teaching skill |
| New or revised in-person deck | [Native OpenSlide workspace](../../docs/open-slide-workspace.md), [activity workflow](../../docs/classroom-activity-workflow.md), local teaching skill |
| Existing historical HTML | Specific maintenance authorization and [legacy lifecycle](../../docs/workflow/classroom-html-lifecycle.md); no new HTML draft |

Choose format before visual advice. Huashu and generic HTML-first skills cannot choose the output format of current Vinh teaching decks. Preserve finished/historical artifacts; format guidance alone does not authorize migration or revision.

For native classroom research/design/copy and QA, the activity workflow owns reference selection, current-version exceptions and [approved-copy/density checks](../../docs/classroom-activity-workflow.md#approved-copy-and-density-checks). New native student body text uses the [current canvas-relative standard](../../docs/classroom-html-standard-2026-10-07.md#2026-11-04未来新制实体课正文字号), not an older reference's smaller type. This rule does not change online PPTX or retrofit completed decks.

Every new/substantively redesigned classroom activity requires real current ChatGPT research before adaptation under [the research owner](../../docs/workflow/classroom-chatgpt-research-gate.md). Preserve bound records, scope, ordering and the hash-valid pre-rule exception; no cosmetic skip or fabricated evidence. Research, content approval, live QA and release are separate, with no additional routine approval stage.

## Task skills and specialized materials

| Task | Local skill or owner |
|---|---|
| Scoped execution, code/tool work or project audit | [Harness](../skills/harness-engineering/SKILL.md) |
| Teaching-material preparation | [Teaching](../skills/ai-teaching-material-systems/SKILL.md), declared name `vinh-teaching-materials` |
| Year 1 Boya Elementary I weekly assessment and Forms/Sheets/audio-dashboard synchronization | [Weekly assessment](../skills/boya-weekly-assessment/SKILL.md), [weekly sync owner](../../docs/workflow/weekly-assessment-sync.md) |
| Chinese midterm/final papers, answer sheets, teacher keys, full listening recordings and exam-file organization | [Exam production](../skills/vinh-exam-production/SKILL.md) and its [required student/teacher delivery structure](../skills/vinh-exam-production/references/delivery-and-qa.md#归位); use the actual current midterm Word as the print reference. Weekly assessment and remote sync retain their own route |
| Explicitly authorized non-course/historical Huashu HTML design | [Huashu](../skills/huashu-design/SKILL.md); inspect availability before using an advertised capability |
| Google Workspace operations | [Google Workspace](../skills/google-workspace/SKILL.md); task authorization and exact-target readback still apply |
| Blooket or Blastroom question bank | [Game question-bank standard and platform templates](../../docs/workflow/blooket-question-bank-standard.md) |
| Teacher read-aloud script | [Teacher-facing PDF standard](../../docs/workflow/teacher-read-aloud-pdf-standard.md); complete script/answers remain teacher-only |
| Audio-dashboard book, lesson, playlist, management or playback page | [Audio-dashboard standard](../../docs/workflow/audio-dashboard-standard.md); retain shared controls, seven management buttons/order and disabled missing destinations; desktop/phone verification |

Select the teaching skill by the exact local path, not a similarly named global HTML-first skill. Use the writing skill appropriate to the course/request language; do not copy project policy into every tool configuration. Video-only routing remains in [the skills index](../skills-index.md).

## Student management system

The active web app is `荣市大学_学生管理系统` in `classroom-tools/student-tracker/`. Adam retired its former name and desktop app; do not restore either. Keep the existing student database and participation counts. Before publishing, verify that the candidate includes the `回答次数` page, uses the existing database, and is the source of future automatic deployments. Never reset, migrate, or overwrite student data merely to restore the app.

Deploy copies under `.agent/deploy-nntq/` and `.agent/runs/20260918-classroom-recovery/` are historical evidence, not current app sources. Do not deploy or copy their branding back into the app.

## Checkout capability preflight

Before online, native classroom or assessment-audio production, use the documented existing workflow environment:

`.agent/workflow-venv/bin/python -B scripts/check_project_readiness.py --capability online|native|assessment-audio`

Choose the actual capability. For an exact assessment add `--exam-id ID --offering-id TERM`; an unscoped assessment pass checks register/runtime availability only. If that interpreter is unavailable, follow [portable setup](../../docs/workflow/workflow-verification.md), do not silently install into system Python. Lightweight governance/identity commands may use system Python where their requirements permit.

`inputs-and-runtime-present` is availability only; scoped content/production and artifact QA gates remain mandatory. Do not switch branches, copy approvals or substitute output formats to pass. Read [project portability](../../docs/workflow/project-portability.md) before sharing or committing workflow changes.
