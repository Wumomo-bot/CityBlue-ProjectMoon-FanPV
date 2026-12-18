# City Blue: scene-by-scene production audit

This audit compares visual samples spanning the 1920 x 1080, 60 fps delivery master with the available production records. A frame confirms a visual result, not the provenance of each layer. Studies and prompt variants are marked separately. Try the methods with original or licensed inputs; this page does not include the production media.

## Act I: Facility and dossier

**00:00–00:20, cutaway into alarm.** Read the same building first as a whole and then at room size. Walls and corridors keep their positions while lights, alarms, and framing change. The [cutaway study](WORKFLOW.md#act-i-build-one-cutaway-not-a-stack-of-screenshots) demonstrates the technique with original geometry.

**About 00:20–00:42, turn paperwork into a scene.** The source renderer gives the paper, headings, stamp, ladder, and timed reveals separate drawing steps. The master moves from a ladder and rank indicator to a personnel grid. To reuse it, place one moving object on a mostly static document and let the cue change that object: a marker climbs, a stamp lands, or a row appears. Make the page readable first, then add type and camera motion. Use your own document and emblems instead of copying the game interface.

## Act II: Group battle, reflection, and doorway

### Group clash: establish, contact, re-establish

**Around 01:17.4–01:19.1.** The development lookbook marks a clash here. An archived treatment starts at about 77.43 seconds and separates ordinary cues from stronger ones with larger camera impulses and extra accents. The master shows a moon-backed lineup, concentrated red/cyan clashes, and a readable return to the ensemble. It contains gameplay imagery; there were also separate cast and staging studies. Do not equate those studies with a wholly custom rendering of the final fight.

![Three original panels: opposing groups, a single contact beat, and a readable return to the formation](images/group-clash-beats.svg)

1. **Establish.** Put three markers on each side, on staggered depth lines. Keep a background landmark and a fixed camera axis so screen direction reads before the movement begins.
2. **Contact.** Move one leading pair first. Place a brief, local accent at the meeting point and reserve the biggest camera impulse for that beat. Keep the other figures in their lanes so the image does not become a full-screen wash.
3. **Re-establish.** Drop the accent and return to the same screen sides. One leader's new position should tell the viewer what changed. Watch it with the effects turned off: if the action stops making sense, the layout needs work before the effects do.

**About 01:23–01:28, mirror fragments.** The master shows the reflection before the cracks. The revision code uses independent polygon masks for fragments and limits the change to a short frame window. Try it by duplicating the clean picture, adding a crack pass, and moving only a few masked pieces at the hit. Replace just that interval so the rest of the edit stays in sync.

**About 01:37–01:39, door light.** Unlike the mirror, the door hides the cut by expanding a bright opening into the next shot. Start the incoming scene with motion already underway. See the [door-light breakdown](WORKFLOW.md#act-ii-make-the-doorway-do-the-transition).

## Act III: Keep the shot plan and selected take separate

**01:38.90–02:30.39.** Give each reference one job: character design, environment, prop shape, or continuity. Use an outgoing clear frame to carry camera direction from one take to the next. Keep more footage than the fixed music cue needs and select the clean movement before committing. Write down the proposed length and the selected edit range separately. When available, keep the run ID and exact input order too.

Two examples from the master show why: the saved one-take Yi Sang wheat-field prompt does not describe the complete mirror-to-book edit on screen; and the Hong Lu close-up and confrontation can be identified visually without inferring the adopted prompt, input slots, or job ID. The well study alone is not evidence it appears in the delivery. See the [seven prompt groups](WORKFLOW.md#appendix-act-iii-generation-prompts-and-reference-assets).

## Finale: Carry motion, then match geometry

**02:30.39–02:38.01.** The underwater descent, vertical camera rise, breach, moon pass, and title form separate beats. Match direction and apparent speed across the water, then align the moon rim with the title ring on the hard cut. Those are two separate checks. Use the [climax recipe](WORKFLOW.md#finale-cut-on-motion-then-match-the-moon) with replacement footage.

## Credits: Make the last card replaceable

**From 02:38.01.** Three picture cards sit beside a rolling credit column, followed by a fixed sign-off and a keyed white avatar. Build those as separate layers so changing a picture card cannot move the scroll. Test the matte over the actual background: remove green spill from the edges without eating the dark line art or white fill. Check the last fade with type and avatar independently visible. The reusable part is the layout and matte check, not the franchise images or logos on the cards.

## Publication boundary

The public material documents the methods, not a full project recovery. Preview stills illustrate results rather than serving as source layers. The original song, official sprites and footage, isolated logos, local generated takes, and per-job generation settings are not part of this audit. The code license does not extend to third-party material.
