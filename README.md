# City Blue: Project Moon Trilogy Fan PV

A non-commercial fan tribute to **Lobotomy Corporation**, **Library of Ruina**, and **Limbus Company**. This repository documents how the scenes were built, how short visual takes were developed, and how the finished shots were made to work together. It is a production breakdown with a selected Python renderer, not the full project.

![Full trilogy frame check](assets/previews/full_trilogy_12frame_qc.jpg)

## Start with the production breakdown

- [**Act I: Build a cutaway the camera can travel through**](docs/WORKFLOW.md#act-i-build-one-cutaway-not-a-stack-of-screenshots). Put the rooms, shafts, and corridors on a shared canvas. Keep lighting and characters separate so the same building works as a wide shot and a close-up.
- [**Act II: Build the transition out of the scene**](docs/WORKFLOW.md#act-ii-make-the-doorway-do-the-transition). Give the Library sequence separate picture layers, then use light from the door to connect it to the next act.
- [**Act II: Stage a readable group clash**](docs/SCENE_BREAKDOWN.md#group-clash-establish-contact-re-establish). Separate the lineup, the contact beat, and the return to a readable wide shot.
- [**Act III: Assign one job to each reference**](docs/WORKFLOW.md#act-iii-assign-one-job-to-each-reference). Lock the character, framing, environment, and continuity separately; reuse an outgoing frame when one scene needs several short takes.
- [**Finale: Carry momentum, then match the shapes**](docs/WORKFLOW.md#finale-cut-on-motion-then-match-the-moon). Connect the underwater shot to the breach, then align the full moon and title ring before the hard cut.

**Try the cutaway study:** [download the standalone HTML](examples/cutaway/camera-study.html?raw=1), open it in a browser, and play the three-second push. Toggle the room lights and layout guides, or scrub to any frame. No install, audio, or game assets are needed.

Read the [scene-by-scene production audit](docs/SCENE_BREAKDOWN.md) for the dossier animation, mirror fragments, and end-card construction. See the [seven Act III prompt and reference breakdowns](docs/WORKFLOW.md#appendix-act-iii-generation-prompts-and-reference-assets) and the [timeline and beat map](docs/TIMELINE_AND_BEATS.md). Use your own art and audio to try the methods.

## Repository contents

- `docs/`: Production walkthrough, prompt and reference breakdowns, and timing notes.
- `assets/previews/`: Cover images and frame checks, not reusable source layers.
- `examples/cutaway/`: Standalone camera and lighting study made with original shapes.
- `scripts/03_climax_dive_to_moon/`: The production snapshot for the dive, match cut, and title reveal. See [Technical reference](docs/WORKFLOW.md#technical-reference) for inputs and limits.

The complete scene-layer kit, working project, generated video takes, original audio, fonts, and finished video are not bundled.

## Special Thanks

Thanks to the people who helped turn rough ideas into a finished PV: **fable5.2**, **gemini Neon**, **gpt dot**, and **happywan**.

## Rights and License

- This is an unofficial, non-commercial fan project and is not affiliated with Project Moon.
- The games' characters, stories, and trademarks belong to Project Moon. The music, "City Blue," belongs to Mili and the relevant rights holders.
- The Python rendering code is licensed under the MIT License. That license does not cover third-party content.
