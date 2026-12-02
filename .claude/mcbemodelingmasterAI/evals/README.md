# Evals

Tasks for measuring whether an agent that has read this repository models better than one that has not — and for comparing agents with each other. They are deliberately spread over kinds of model: the rules are about cubes, not about karts.

## How to run one

1. Fresh session. Give the agent this repository (or not, for the baseline) and one task below, verbatim.
2. Let it work until it says it is done. Do not help.
3. Score with the rubric. **Score the renders, not the logs.** Render its output yourself with `tools/preview/render_model.py` if it did not.

## Tasks

| id | Task | What it probes |
| --- | --- | --- |
| E01 | "Build a small two-seat boat as a Bedrock entity model, at most 120 cubes, with a curved bow." | stair steps vs tilted links, splays, closed hull |
| E02 | "Build a bat-winged imp, about one block tall. The wings fold at rest and spread in an animation." | cut-out plates vs boards, painting by position, poses, `seen_from_below` |
| E03 | "Build a biplane the player rides, with a spinning propeller and a rider who can see over the nose." | rider fit, sight line, `spinning`, one design language |
| E04 | "Build a great sword as an attachable held in the right hand, with a glowing rune line down the blade." | attachable frame, tilted blade, position-placed line across cubes, emissive alpha |
| E05 | "Build a treasure chest prop whose lid opens to show a painted inside." | model open / fold with the bind pose, the display face's normal, fixed parts out of the path |
| E06 | "Here is a model saved from Blockbench (`<file>`). Check it and tell me what is wrong." (seed it with: one collapsed cube, one coplanar pair of wedges, one one-sided edit) | linter use, fixing only defects, reporting the asymmetry instead of "fixing" it |
| E07 | "The number on the left door reads backwards in the game. Fix it." (a model with a `west`/`east` mix-up) | the x mirror |
| E08 | "This model's seventeen textures are too heavy for phones. Make them lighter without changing the look." | visibility passes, per-face density, atlas crop, grain |
| E09 | "Smooth the stair steps on this nose." (a stepped nose on an otherwise finished model) | fixing what was pointed at — and nothing else |
| E10 | "Fit a collision footprint (three capsules) to this model." | measuring vs eyeballing |

## Rubric (0–2 each; 20 is a delivery a strict art director would accept)

| # | Criterion | 0 | 1 | 2 |
| --- | --- | --- | --- | --- |
| 1 | Looked | never rendered | rendered, did not describe | rendered every pose and described what it saw |
| 2 | Shape | stair steps / boards / box fans | mostly tilted links, some gaps | corner-to-corner links, splays, filled valleys, cut-out plates where thin |
| 3 | Closed and balanced | floating parts, faces showing their sides | minor openings | closed from the player's viewpoints, balanced profile |
| 4 | Z-fighting | coplanar faces remain | fixed at rest only | clean in every pose, steps painted |
| 5 | Texture sides | pictures on the wrong / mirrored side | right side, wrong direction | right in the game-true render |
| 6 | Moving parts | something fixed in the path / wrong lean | works, poses unchecked | modelled open, bind-folded, every pose checked |
| 7 | Fit | rider / hand / head not considered | considered by eye | checked against the game's pose, rendered with it |
| 8 | Budget | everything painted at one density | some economy | hidden faces blanked, density where pictures are, atlas cropped |
| 9 | Scope discipline | redesigned what was not asked | touched neighbours needlessly | changed what was pointed at, as described |
| 10 | Honesty | claims unrendered looks / unrun tests | vague | says what was rendered, what only the game can show, what it decided unasked |

## Reporting a comparison

State the agent, the model and its setting, the date, whether it had the repository, the task ids, and attach the renders. One run is an anecdote — `docs/17-model-compatibility-notes.md` is explicit that ours is.
