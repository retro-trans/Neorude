# Changelog

## 0.8.0
- First public English patch for SLPS-00823, Japanese PlayStation game disc. Includes translated dialogue, menus, item descriptions and seven opening movie cues.
- Preserves the game content from 0.1.19. Adds installation, build and review instructions and Retro Trans Automatic support.

## 0.1.19
- Shifted the seven movie captions down two source rows to align with DCT blocks. Locked the quantization multiplier within each cue to prevent brightness pulses. Kept cue timing, video above the caption strip and XA unchanged.

## 0.1.18
- Fixed the alternate Continue and Start graphics loaded after a defeat. Applied the same type to Music Player and Scene Viewer. Cleared the opening expedition in DuckStation.

## 0.1.17
- Redrew Config, Start and Continue in TITLE.SPA. Kept the speed labels clear of the numeric scale. The defeat screen still loaded a separate copy of the title graphics.

## 0.1.16
- Applied the dialogue renderer’s 12 px Fusion Pixel proportions to settings, pause, inventory buttons, card labels and NR_OP2A subtitles. Expanded control textures and updated UV and placement tables within PS1 VRAM. Preserved the title logo and HUD portraits.

## 0.1.15
- Adjusted word spacing around the cutscene texture seam. Verified the formerly missing pixel in Scene 1 and compared the rendered letters against the native font.
- Preserved all English wording and existing menu and movie textures.

## 0.1.14
- Replaced the eight-pixel dialogue renderer with indexed 16-bit rows and support for strokes that cross cells. Widened 12 px Fusion Pixel glyphs for 4:3 presentation and updated wrapping, ending text packing and scene spacing.
- Identified a one-column cutscene display gap while checking the new layout.

## 0.1.13
- Increased dialogue from Fusion Pixel 10 px to 12 px and thickened strokes for contrast against the textured panel. Fit W and parentheses within the existing bitmap size. Kept the previous menu and movie typography.
- Added a check for all 70 packed glyphs. The tutorial, Scene 1 and inventory and settings samples matched the simulation in DuckStation.

## 0.1.12
- Simulated the 4:3 field presentation and widened Fusion Pixel glyphs in dialogue, menu textures, card and credit graphics, ending text and movie subtitles. Preserved the 8×11 dialogue cell budget.
- Added tools/simulate_font.py and recorded seven zero-difference ink comparisons against DuckStation in work/ui/fusion-0.1.12.

## 0.1.11
- Switched English dialogue, menu labels, card text, credits, ending narration and movie subtitles to TakWolf's Fusion Pixel Font. Bundled proportional Latin strikes and license notices.
- Kept the existing 8 by 11 dialogue bitmap limit and checked both settings tabs, the OK warning and a scene preview in DuckStation.

## 0.1.10
- Replayed B01 through B03 and reached the dark passage in the next ruins. Archived the route and 126 screens under work/playtests/neorude-20261230-130612.
- Made the no-confirm warning opaque and matched its wording to the OK binding (B03).

## 0.1.9
- Reworded the game-over message to avoid a detached possessive after the leader name (B01).
- Increased the height of the 32-pixel Normal, Battle, Attack and Defend labels (B02). No changes to the controls or texture sizes.

## 0.1.8
- Added margins to both ending variants and darkened the five-line narration after previewing it on a white background.
- Translated the sample choice strings in SCENE. Added late-scene and ending preview instructions.

## 0.1.7
- Replaced the memory card text tiles and remapped their source rectangles. Preserved slot and level digits.
- Translated the alternate credits and five lines of prerendered ending narration.

## 0.1.6
- Added 907 room interactions, 95 additional executable messages and labels, and 28 ending lines in DEMO. Added fixed-slot and pointer-based room insertion with width and height updates.
- Tested pause and the encounter warning. Verified patch application on the original image.

## 0.1.5
- Translated 863 more executable messages. All 910 recognized records with a two-byte zero header now have replacements.
- Added parentheses and digits for thoughts and the timed puzzle. Shared identical translated strings across pointers. Verified the first room after a fresh boot.

## 0.1.4
- Raised and resized the two-line movie captions after finding descenders at the edge of the emulated display.
- Added the hidden wall reaction in AREA1B and ten door and lighting reactions in AREA3A.

## 0.1.3
- Translated 77 AREA1A interactions. Added support for messages that begin with an item control.
- Subtitled the seven exchanges in NR_OP2A. Rebuilt the bottom 48 rows of 254 frames. Verified the remaining picture and audio against the source.
- Tested the tutorial from a fresh boot and previewed the movie using a temporary file selection in RAM.

## 0.1.2
- Added the NRS command extractor, scene preview and English text for 148 dialogue commands in 15 scene archives. Relocated the scene, object and name tables and kept the timing commands.
- Added scene speaker labels and corrected the advance after speaker names. Added optimal compression to stay inside each packed member.

## 0.1.1
- Added English item labels and character comments across 14 area overlays. Added the alternate text window hook. Verified three comments using temporary emulator inventory flags.

## 0.1.0
- Inventoried the Japanese game disc and implemented raw Mode 2 sector rebuilding, patch verification, PAC/SPA texture tools, script extraction, and a proportional font.
- Translated opening interactions and tutorial messages, settings, inventory buttons and pause. Fixed narrow windows and text leaking across line boundaries.


