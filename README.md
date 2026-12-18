# City Blue: Project Moon Trilogy Fan PV

A non-commercial fan tribute to **Lobotomy Corporation**, **Library of Ruina**, and **Limbus Company**. This repository contains the Python pipeline for frame-accurate kinetic typography, optical-flow retiming, targeted video fixes, chroma keying, and audio-synced assembly using OpenCV, Pillow, NumPy, and FFmpeg.

![Full trilogy frame check](assets/previews/full_trilogy_12frame_qc.jpg)

## Highlights

- **Audio sync:** The 2:57.58 cut (1280 × 720 at 60 fps) uses a single lossless audio track. Audio cross-correlation measured no offset at five checkpoints.
- **Two-font typography:** Playfair Display Black Italic and Anton are timed against vocal and kick-drum peaks. Key examples include the hard cut to MOON at F102, TU TU TI LI LA at F107–F121, CITY at F134, BLUE at F141, and TRUTH at F018.
- **Moon-to-title match cut:** The full moon's measured center and radius (474, 308, R=304) align with the electric-blue CITY BLUE ring with no pixel offset.
- **Credit sequence:** First Trumpet from Lobotomy Corporation, the Art Floor beer-can scene and Angela from Library of Ruina, and Hell's Chicken from Limbus Company appear alongside scrolling production credits and a 5.29-second chroma-keyed avatar outro.

| Climax: Dive to Moon to CITY BLUE | End credits and keyed avatar |
| :---: | :---: |
| ![Climax frame check](assets/previews/climax_dive_moon_cityblue_qc.jpg) | ![End credits frame check](assets/previews/end_credits_v5_avatar_qc.jpg) |

## Production Workflow

Read [How City Blue was made](docs/WORKFLOW.md) for the scene-building, timing, and assembly process. For exact cue times, see the [timeline and beat map](docs/TIMELINE_AND_BEATS.md).

## Repository Layout

- `docs/TIMELINE_AND_BEATS.md`: Full timeline, beat cues, and technical notes.
- `assets/previews/`: Frame checks and cover previews.
- `scripts/01_act3_assembly/`: Audio-synced assembly for the ten Act III Sinner segments.
- `scripts/02_subtitles/`: Kinetic typography scripts for Don Quixote and Meursault.
- `scripts/03_climax_dive_to_moon/`: Optical-flow retiming and glitch cuts for the dive-to-moon climax.

## Setup

Install FFmpeg separately, then install the Python dependencies:

```sh
pip install -r requirements.txt
```

The repository does not bundle the original audio recording, standalone official logo files, fonts, or the finished video. To reproduce the edits locally, supply audio, fonts (`Anton.ttf` and `PlayfairDisplay-BlackItalic.ttf`), and visual inputs you have permission to use, then configure the paths at the top of each script.

## Special Thanks

Thanks to the people who helped turn rough ideas into a finished PV: **fable5.2**, **gemini Neon**, **gpt dot**, and **happywan**.

## Rights and License

- This is an unofficial, non-commercial fan project and is not affiliated with Project Moon.
- The games' characters, stories, and trademarks belong to Project Moon. The music, "City Blue," belongs to Mili and the relevant rights holders.
- The Python rendering and assembly code is licensed under the MIT License. That license does not cover third-party content.
