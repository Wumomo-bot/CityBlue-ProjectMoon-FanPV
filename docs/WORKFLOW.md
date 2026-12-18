# How City Blue was made

This is a production walkthrough for the Project Moon trilogy fan PV, not a one-command rebuild. The public repository contains selected editing scripts and stills. It does not contain the complete working project, generated video takes, music recording, font files, or standalone game artwork.

## 1. Map the music before drawing the shots

Start with one continuous master audio track. Mark lyric entries, downbeats, and the act transitions on that track. Use the [timeline and beat map](TIMELINE_AND_BEATS.md) as a cue sheet; its event times are more useful than any assumption based on the track's average tempo. Decide which cues earn a hard cut, a typography hit, or a camera move. Keep the audio continuous while replacing pictures.

## 2. Build the scenes and separate the moving parts

- **Act I, Lobotomy Corporation:** The opening company is a custom 2D cutaway, laid out on a 1617 x 906 scene coordinate grid. The wide shot uses seven main department blocks, five secondary rooms, 30 containment cells, 22 corridor spans, and 13 shaft sections. The renderer draws the surrounding structure, cells, corridors, shafts, and rooms in that order. Rooms can light up by row, and the camera moves over the same layout rather than cutting between unrelated backdrops. The close view adds a bridge and landing. Characters, Abnormalities, HUD, and lyric type are separate passes from the architecture. Some room highlights are drawn into the room art; flashes and alarm tint are separate. The rendered scene is not a screenshot of a facility from the game.
- **Act II, Library of Ruina:** Block out the story beats first, then place scene imagery and text as separate elements. Carry the same master audio and typography rules across the transition. At the cut around 1:38.90, the warm door-light bloom bridges the move into Dante's darker forest scene. The first two acts are not covered by the published Act III assembly script.
- **Act III, Limbus Company:** Prepare a clean picture take for each character section before adding kinetic type. Review silhouette, camera direction, expression, and continuity before choosing a take. For the diving group, the final group image was iterated as one composition; isolated pose drawings were explorations, not proof that the final shot was assembled from all 13 cutouts. Use the rising camera path and water spray to connect the dive and the moon-bus shot. Match the moon to the title ring on the music hit, not with a soft crossfade.

## 3. Add type and repair motion

Use the two production typefaces (Playfair Display Black Italic and Anton) and keep the placement anchored within each composition. Align whole-word reveals to specific frames. Examples: Don Quixote's three-step accent and the instant cut to the moon used fixed frame cues. The climax renderer applies optical flow during selected motion intervals; hard cuts are kept as cuts. Spot fixes are easier to review when you render them against the same picture take and audio, rather than changing all three at once.

The ending uses three separate scene cards, scrolling credits, and a keyed hand-drawn avatar. Keep the card imagery, titles, and avatar separate if you want to swap them without rebuilding the whole outro.

## 4. Use the scripts in the right order

| Script | Inputs you provide | Output and role |
| --- | --- | --- |
| [Don Quixote subtitles](../scripts/02_subtitles/render_don_subtitles_v5_truthlocked.py) | Clean character shot, fonts, and timing references | Frame-timed subtitle composite for one Act III segment. |
| [Meursault subtitles](../scripts/02_subtitles/render_meursault_v9_exact_lyrics.py) | Clean character shot and fonts | Subtitle composite for one Act III segment. |
| [Act III assembly](../scripts/01_act3_assembly/render_limbus_act3_assembly.py) | The selected segment renders and a continuous audio reference | Aligns ten prepared character segments starting at 98.90 seconds. It does not render the opening, climax, or credits. |
| [Dive to moon](../scripts/03_climax_dive_to_moon/render_dive_to_cityblue_v16_finalsynced.py) | Selected motion takes, title artwork, fonts, and the audio reference | Retimed dive, moon match cut, and beat-synced climax. |

Install dependencies from [requirements.txt](../requirements.txt). These are production snapshots with machine-specific paths; point the input, font, and output settings to files on your own machine before running them. Run the subtitle scripts for the segments you want to replace before assembly. The two subtitle scripts are examples, not renderers for every segment. Verify your input dimensions and frame rate against the script's settings; the later 1080p60 distribution export is not the native render size of every stage.

## 5. Assemble and check the delivery copy

Review the joined picture against the continuous master audio. Revisit the cut at 1:38.90, the first frame of each hard cut, and the underwater-to-moon-to-title transition at normal speed and frame by frame. Check for stray caption frames, image ghosts across cuts, and new audio offsets after export. The 1080p60 distribution copy was assembled from the first two acts and the final Act III plus credits. The X version was split at the same 1:38.90 door transition, with Part 2 posted as a reply.

## What is reusable today

The timeline, selected renderer code, typography decisions, and cueing approach are documented. The exact opening rebuild also needs the separate architectural modules, their anchors, layer order, and a clean assembled reference. Those are not included here yet. Reuse only inputs you have permission to use; the code license does not grant rights to third-party footage, game art, logos, music, or fonts.
