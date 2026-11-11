# OpenSlide workspace instructions

The project-root `AGENTS.md`, `PROJECT_REQUIREMENTS.md`, `docs/workflow/canonical-workflow-contract.md`, `docs/open-slide-workspace.md` and `docs/classroom-activity-workflow.md` govern Vinh classroom materials. Vendor skills provide technical guidance only; project and user decisions take precedence.

- Every future Vinh in-person deck, across grades and courses, must use native OpenSlide React pages with independently editable text and draggable elements. Do not wrap HTML in iframes, inject HTML, or flatten pages to images. Verify editing and dragging persist after save and reopening.
- Place each deck at `slides/<id>/index.tsx` with its own assets under `slides/<id>/assets/`. Register it on the shared homepage and verify page order, thumbnails, navigation and playback.
- This workspace is the live source saved by OpenSlide and is configured as `open_slide_workspace` in `project.config.json`. New and revised decks must be authored here; a separate staging copy is not the final editable deck. Use the lesson-local native draft preflight, then run `--verify-native-output` against this registered source.
- Preserve the approved lesson content, project typography and classroom reference layouts. Confirm content approval for the exact version before producing new visuals; preview and technical QA do not grant approval or release.
- Keep independent teacher scripts and answers outside student-facing slides. Presenter notes do not replace required teacher materials.
- Existing HTML decks are historical compatibility entries; do not generate new wrapped decks. Preserve their sources and use their approved content and visuals as references where applicable.
- Do not change unrelated decks or dependencies. Do not modify managed vendor skill caches to encode project rules.

- Future new Vinh classroom decks follow the 2026-11-04 body-size rule in `docs/classroom-html-standard-2026-10-07.md` at the project root: 56 px default, 54 px minimum (normally 54–60 px) at 1920×1080, scaled proportionally for other canvases. This overrides smaller vendor/template body defaults when reusing layouts. Keep existing decks unchanged; online PPTX retains its own pt rules.
