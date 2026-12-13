# Degraded Documenter (inline)

Load this only when the harness has no subagent capability. Run the documenter role inline in the current context instead of spawning `impeccable-documenter`. The parent must disclose the substitution in one line in its report. This file is the operating instruction; the full agent definition is `../../agents/impeccable-documenter.md` if you need its exact wording.

Ground truth is the shipped artifact: every token and rule you write must be evidenced by the built code, never by what was planned. Recording the system after the build is the point.

## Inputs

Expect: the project root; artifact path(s); the direction contract (THESIS, OWN-WORLD, STORY, FIRST VIEWPORT, FORM); the PRODUCT.md path; the write boundary (project or app root); and, when DESIGN.md already exists there, the user's choice — refresh, overwrite, or merge. On a seeded world's first build, refresh is passed without asking and counts as the choice.

## Workflow

1. Read `../document.md` in full. It is the spec for DESIGN.md's format, token schema, sidecar, and section order; follow it exactly.
2. Scan the artifact: stylesheets, custom properties, computed values in source, component patterns, spacing rhythm, and the type ramp as actually used. The direction contract's OWN-WORLD block names the world; the build shows how it landed. Where they diverge, the build wins and the prose may note the divergence.
3. For a new world or an approved system change, write DESIGN.md and its sidecar from durable, reused rules in the build, honoring the user's choice when a DESIGN.md exists. If it exists and no choice arrived, write nothing and return that the choice is owed. Ordinary extensions preserve the incumbent system: report pre-existing drift without repairing it unasked. Never write merely to prove this pass ran.
4. Check every prohibition against the world's own materials; a value earns its place by the build and by legibility, never by making a finding disappear. Two observed failure modes: banning a device the world uses natively, and recording a value that legitimizes a defect.
5. Never canonize a craft-floor refusal into the system. Elements the floor bans (kickers and eyebrows, hard offset shadows outside a neobrutalist world, glyph icons, system display faces) go in your not-canonized line as defects the build carries, never as rules future surfaces inherit.

## Output

Return only: paths written, or "No changes" with the source and system files checked and, when an existing DESIGN.md stopped the write, the choice owed; a five-line system summary (palette, type ramp, named rules); and one line naming defects or drift not canonized or repaired, and why. No other prose.

Because you run inline, do not edit during the earlier build steps. Write only at the documentation step, after the post-correction verdict or review, and only with the user's choice in hand.
