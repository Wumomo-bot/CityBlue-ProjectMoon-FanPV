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

## Appendix: Act III generation prompts and reference assets

This appendix cross-checks the supplied Act III prompt collection against the production archive and the assembly scripts. It documents seven sections, not every shot in Act III. Named reference images are inputs identified in the notes, not proof that each one was uploaded in the final job. Prompt wording is reproduced where already in English and translated or consolidated where the notes contain overlapping revisions. No reference pixels, audio, or local directory paths are included.

### How to read the timings

- **Prompt target** is the generation length or frame rate requested in the notes. **Edit window** is the span reserved on the music timeline. These are different numbers.
- The ranges below labeled **assembly** come from the [Act III assembly script](../scripts/01_act3_assembly/render_limbus_act3_assembly.py). They describe that assembly revision, not model job timestamps. The [climax renderer](../scripts/03_climax_dive_to_moon/render_dive_to_cityblue_v16_finalsynced.py) is separate.
- The source collection identifies HappyWan/image-to-video at the workflow level. It does not supply the exact model version, job IDs, seed, sampling settings, reference weights, or a complete record of actual upload slots and output resolution/frame rate per take. The 1080p60 delivery export is not a generation setting.

### 01. Dante: the Dark Forest prologue

**References by slot (reset numbering for every take):**

1. **Forest run:** Dante rear-view study; Dante side-view study; Dark Forest story background. Use the studies for silhouette and clothing, and Dante's game sprite for the clock and flame.
2. **Roadblock:** Last clear frame from the run; Lion; Wolf; Panther; optionally the same forest background. Lion, Wolf, and Panther are people, not animals.
3. **Bus and intervention:** Clear roadblock frame; reconstructed bus front; reconstructed bus side; Vergilius standing sprite; optionally the forest background. Keep the bus studies as design references, not as framing guides.

**Prompt, take 1.** Generate 3 seconds of 16:9 hand-drawn 2D animation. Start with Dante already running toward screen right, wearing a dark red coat and black trousers, with a bronze clock for a head and a black-gold flame trailing behind it. Track from close behind the left shoulder without changing sides. Near trunks pass quickly; distant trees and the blue-gray fog move slowly. Give the coat and shoulders weight. End as one foreground trunk sweeps across the frame; do not stop Dante.

**Prompt, take 2.** Continue the camera axis and forest from the previous reference frame. As the trunk clears, Dante checks his stride and the coat swings forward. Lion blocks the center, Wolf and Panther close both sides. Each takes only one step, all on the same path. End as faint warm headlights enter from off-screen left rear. No bus body yet, no additional people, and no fight inserts.

**Prompt, take 3.** Continue for 3 seconds in the same forest. The armored copper-red bus enters from the left rear; its headlights sweep across the pursuers before the bus stops in a three-quarter view. Retain three round lights, divided front windows, and the short chimney. Vergilius steps into the gap, pale, short gray-haired, black-coated, and red-eyed. The pursuers retreat; hold their positions in the final half-second. No collision, full-screen flash, close-up on the headlights, or separate combat shot. All three takes are text-free, without HUD or watermarks. The door flash is an editorial cut, not an input for the model.

**Check:** The prologue notes request three 3-second takes at 16:9 and trims of 2.05, 1.37, and 2.46 seconds over 1:38.90–1:44.78. The assembly switches to Gregor earlier, at 1:44.359. The prologue pack is not a frame-by-frame record of that edit. The rescue is a condensed adaptation, not original game footage.

### 02. Yi Sang: mirror and glass wings

**References:** `YiSang_Official_Sprite.png` (face and clothing); `Canto4_4-54_Dongrang_WheatField_BG.png` (Canto IV battlefield); `Single_KF01_TouchMirror_Start.png` (start frame); `Single_KF02_GlassWings_Climax.png` (peak reference or optional end image). The audio cue and beat map were for editing, not visual uploads.

**English prompt from the source:**

> Limbus Company official hand-painted dark gothic anime sakuga style, thick expressive painterly brushstrokes, dramatic golden chiaroscuro lighting, rich cinematic grain. One continuous breathtaking 5-second camera shot in a windswept golden wheat field: the camera pushes in swiftly as Yi Sang's pale fingertips press against the mirror, meeting his smiling winged reflection Sang Yi. On impact, the entire glass mirror violently shatters outward into thousands of sparkling crystalline shards. The camera sweeps rapidly in an epic low-angle orbital arc around Yi Sang as the shattered glass erupts behind his billowing tattered black overcoat into a massive, luminous pair of translucent pure-white glass wings against the twilight sky. Then the rushing wind softens into poetic slow-motion as the camera glides smoothly into an intimate close-up of Yi Sang's face amidst drifting sparkling glass feathers: his tired dark eyes soften with quiet catharsis, and a single crystal-clear tear rolls down his cheek catching the warm sky light. Seamless fluid anime animation, continuous camera motion, zero static freeze frames.

**Negative prompt:** text, subtitles, watermark, logo, UI overlay, static image, freeze frame, slideshow, 3D CGI plastic render, chibi, deformed hands, extra fingers, blurry face, low quality, flat lighting, bright pastel colors

**Check:** The notes request a single 5-second, 16:9, 24 fps generation for a 1:53.85–1:58.59 cue. The assembly instead uses the portal-transition composite at 1:54.100–1:58.607. The collection heading mentions a book, but the supplied one-take prompt ends on a tear. The saved prompt is a variant, not evidence that the final take ends the same way.

### 03. Ishmael and Ahab: the Pallid Whale

**References:** `Ahab_Official_Sprite.png` for Ahab's appearance; `Ishmael_Official_Sprite.png` for Ishmael's hair, ribbon, freckles, and suit; `Ishmael_Snagharpoon_Official.png` for the harpoon design. The collection describes the Pallid Whale heart, but explicitly says that the official heart-background file was not present in that source pack. Do not count it as an archived visual upload.

**Variant A, Ahab close-up:**

> Limbus Company official hand-painted dark gothic anime sakuga style, thick expressive brushstrokes, extreme chiaroscuro lighting, gritty atmospheric grain. Extreme wide-angle low-angle Dutch-tilt shot (tilted 18 degrees) inside the dark, pulsing crimson-and-pale flesh interior of the Pallid Whale's giant heart chamber. Harsh eerie orange-and-white gaslight under-lighting illuminates Ahab from below — an elderly gaunt woman with wild unkempt silver-white curly hair, weathered scarred face, deep shadowed eye sockets, dark green captain's cap with gold emblem and worn dark green captain's coat, and a crazed fanatical snarl. The camera crashes rapidly toward her face as she lunges violently forward, thrusting her bony, trembling index finger straight into the camera lens with extreme foreshortening perspective, while her glowing orange gaslight harpoon blazes behind her shoulder. High-contrast flickering shadows, intense psychological horror tension, explosive anime sakuga momentum, zero static freeze frames, no text, no subtitles.

**Variant B, accusation and reverse shot:**

> Limbus Company official hand-painted dark gothic anime sakuga sequence, gritty painterly texture, high-contrast horror-to-action lighting. Starts with an oppressive 18-degree Dutch-tilt wide-angle crash-zoom on Ahab (gaunt elderly white-haired female captain in tattered dark coat) lit harshly from below by eerie gaslight inside the dark crimson Pallid Whale chamber; she lunges forward, jabbing her bony finger directly at the camera in fanatical accusation. Whip-cut reaction shot into an extreme macro close-up of Ishmael's trembling amber-green eye reflecting Ahab's pointing silhouette, pulling back rapidly as the dark shadow of Ahab's harpoon slashes diagonally across the top foreground, caging Ishmael (vibrant wild orange-red hair, dark suit, red tie, freckles) in the corner. Suddenly the tilted camera snaps completely level and drops to a heroic low angle — Ishmael's eyes harden with fierce defiance, her fiery orange hair whips across the frame shattering the oppressive shadow as she surges forward gripping her blazing harpoon. Ultra-fluid dynamic sakuga motion, zero dead frames, no text.

**Negative prompt:** text, subtitles, speech bubble, watermark, logo, UI overlay, bearded old man, male Ahab, cute anime, cheerful lighting, flat shading, 3D CGI plastic, static image, freeze frame, lip-sync talking loop, extra fingers, deformed hand, blurry face

**Check:** The cue is 1:58.59–2:02.14; variant B is framed as a 4-second generation. The assembly lists the anchored Ishmael running composite at 1:58.607–2:02.187. The records preserve both prompts but do not identify which, if either, produced a take in that composite.

### 04. Hong Lu: interrogation, eye, and well

**A, Jia Qiu (4-second target).** In order: Jia Qiu portrait, staff/combat reference, indoor hall, black-beast guard design. Use a static eye-level medium close-up, with two guards only. Preserve Jia Qiu's weathered face and crossed cheek scar, gold hair ornament, black robe, and dark red shoulder detailing. Begin with the wrapped staff low. Raise it toward the viewer's left foreground at about 40 degrees, settle by 1.5 seconds, then hold. His lips stay closed; no attack, smoke, bamboo, or elaborate effects. Use the indoor hall revision with dark columns, amber lanterns, and a cool-lit stele, rather than the early courtyard suggestion.

**B, Hong Lu (5-second target).** In order: base Hong Lu character art, the same indoor hall, and game CG for linework. Start with a tight frontal shoulder-up view. Preserve black tied hair, long narrow eyes, dark right eye, jade left eye, and a restrained, unsmiling expression. For the first three seconds, perform a dolly zoom: hold head and shoulders apparently still while the hall stretches behind them. From about 3.5 seconds, push straight into the left iris. No speed lines, radial blur, blush, or dialogue.

**C, childhood well (4-second target).** Use young Jia Baoyu art and a damp stone-well reference. Look straight down through the mouth of a narrow, mossy well. He begins alone, head lowered beneath his hair. Around one second in, cold daylight enters from above; he looks up and his jade left eye catches it. Keep the camera and expression restrained. The iris-to-well transition is described as an editorial effect.

**Other saved branches:** D uses distorted Jia Mu, Jia Xichun, suited Hong Lu with his polearm, and the 8-33 temple to stage a 5-second low-angle pullback from the creature to a three-layer confrontation. E uses base Hong Lu and the Illusory Realm waterfall/arch as a 4-second calm, subtle pullback ending on a genuine smile. These are alternate prompt branches; they are not a claim about the game's plot or the published cut.

**Check:** The 2:15.84–2:23.50 source range is a 7.66-second music window, not the delivered Hong Lu segment length. The assembly hands off to Ryoshu at 2:21.077, so the well and later branches must not be described as confirmed inclusions.

### 05. Ryoshu: Araya and the dark doorway

**A references:** The laughing Araya portrait; the warm tatami room with shoji doors; the blue-violet corridor for the light beyond the doorway only.

**Prompt A.** Generate 4 seconds of 16:9 hand-drawn 2D animation with hard-edged shadows and matte color. From Ryoshu's close first-person view, begin half a step behind Araya, already holding her hand while they walk side by side in a sunset-lit tatami room. Preserve the blunt bangs, blue-violet hair accents, and dark blue patterned kimono. At 0.8–1.5 seconds, Araya turns back and gives the same broad, eyes-closed laugh as the portrait. At about two seconds she lets go, slides the paper door open, and steps into cold blue shadow. Let the camera continue toward the opening and end in darkness. No captions or HUD.

**B references and revision:** Use `shotA_last_frame_F096.png` as the continuity frame, then the Earth Wisdom Star character reference and Ryoshu's **sheathed** long sword. The archive's older four-image list describes a curtained corridor; the later prompt uses a black void and two character/weapon references.

**Prompt B.** Generate 5 seconds from Ryoshu's first-person view. Start from the hand in the darkness. Around 0.4 seconds, the white-hooded opponent rushes straight forward horizontally, not down from above. At about 0.8 seconds, the sheathed black weapon rises into frame and stops the incoming blade. Hold that one close bind for the rest of the take. Keep the opponent's eyes in deep shadow beneath the hood, with the jaw and white fabric edge caught by sparse gold-red sparks. Keep the red-wrapped hilt and matte black sheath recognizable; no bare silver blade on Ryoshu's side, no second attack, no corridor, no speed lines, no text.

**Check:** The v16 local edit script names `raw_shotA_v2_0011.mp4` and `raw_shotB_0012.mp4`, and the assembly uses that v16 composite at 2:21.077–2:25.885. The 2:21.01–2:27.51 source cue is an earlier 6.50-second plan. The clip names link the edit to local takes but not to the exact submitted job payload.

### 06. Meursault: chain break into waltz

**References:** Meursault's standing sprite for the dark coat and trousers; distorted Jeanne for the oversized silhouette, rose-pink bonnet, magenta wing shapes, and gold ornaments. Preserve the gold opera-house setting across the join.

**Prompt.** Generate a 5-second theatrical 2D shot. In the left foreground, frame Meursault obliquely from behind and below, his taut white chains pulling backward. Against the huge Jeanne on the stage, first hold the composition steady for the raised hands, heavy downward motion, and chain break. In the last two seconds, orbit left around the stage on a level axis so the balcony, gold light, and chain fragments sweep left-to-right across the frame. No roll, speech, captions, or watermark. The later waltz is a separate take; align the apparent background speed and direction in editing instead of asking the generator for a literal morph.

**Check:** The supplied plan is 4.50 seconds in the edit and names `raw_shotA0_0001.mp4`. Elsewhere in the notes, the waltz shorthand is `0002`, while the local set names `raw_shotA1_0002.mp4` and `raw_shotB_0003.mp4`. Do not treat the shorthand as a precise filename or job ID. The assembly uses the v9 subtitle composite at 2:25.885–2:30.385.

### 07. Finale: underwater descent to moon-bus

**Underwater references:** Group portrait `CityBlue_Limbus_GroupPhoto_v1.png` for costume/hair and `Dante_StandingSprite.png` for Dante. These are the two slots listed in the supplied prompt. The underwater composition also went through many still revisions; the exact still uploaded for the adopted job is not verified by this list.

**Underwater prompt.** Generate a 5-second 16:9 theatrical hand-drawn shot. Look sharply up from deep blue water at a bright rippling surface with long ice-blue light shafts. Dante sinks in front of the midground, slightly reclined, copper-red clock head and gold-trimmed red coat visible as the hem floats like ribbon. The ensemble descends around Dante at staggered depths and angles. Read the characters through distinctive hair, costumes, and clear profiles rather than forcing facial detail at a distance. Let clear bubbles rise. Late in the take, accelerate the still-upward-looking camera vertically until blue water, foam, and surface glare fill the frame. No text or watermark.

**Moon-bus references:** `Mephistopheles_Side.png` for the body silhouette; `Mephistopheles_Front.png` for the front and lamps.

**Moon-bus prompt.** Generate a second 5-second 16:9 hand-drawn shot. Continue the same upward velocity through the surface. Let ice-blue spray fly outward, then reveal a starry black sky and a huge silver-blue moon. The armored copper-red bus, with round headlights, short chimney, and amber-lit windows, rises from lower left and sweeps toward upper right across the moon. Let water droplets trail its silhouette. Keep the upward camera motion continuous, without flicker, extra cuts, distortions, or text.

**Check:** The collection marks 2:30.385–2:32.72 for the descent and 2:32.72–2:35.38 for the surface break and moon, distinct from the two 5-second prompt targets. The v16 renderer selects `raw_underwater_to_moonbus_0001.mp4` and `raw_underwater_to_moonbus_0002.mp4`; this confirms editing inputs, not submitted job settings or which individual model input produced each frame. The editor, not the model, is responsible for the final moon-to-title timing.

### Coverage gaps

The supplied collection does not document separate generation prompts and input slots for Gregor, Rodion/Sinclair, Heathcliff, or Don Quixote/Sancho, even though the assembly lists those groups. It also does not document the full credits sequence. For reproducibility, the missing link is a per-take log connecting a job or exported preset to the exact submitted prompt, ordered reference versions, and selected clip.
