# Debugging Neorude

Use the project copy of DuckStationAI in work/source/duck. tools/profile.py initializes it once from E:/Emu/DuckStationAI. It requires muted audio and Null output and sets volume to zero. Its private desktop is Neorude_00823_private and debugger port is 24823. Use only this copy. Avoid other emulator sessions.

~~~powershell
$duck='work/source/duck/duck.py'
py -3.11 $duck start --debug --wait 100 'work/output/Neorude EN 0.8.0.cue'
py -3.11 $duck act --fast wait:1400
py -3.11 $duck act circle:60 wait:400
py -3.11 $duck shot
py -3.11 $duck stop
~~~

Timing varies by machine. Check the returned screenshots each step. Triangle opens inventory and Start opens pause during free movement. Use tools/audit.py EXE-9E568 for a local source lookup. The matching screenshot in work/ui uses the same ID. EXE IDs point at the original two-byte header. Add 0x8000f800 to file offsets for RAM, following work/source/map.json for relocated entries. Overlay base is 0x800ce444. NRS IDs use scene name and original uncompressed command offset. Use tools/show_scene.py 1 for local context.

## Preview without changing the disc

* For the opening movie, stop on the developer logo or title. Check debug read 0x800c0fcc 8 for 4e525f4f50314100. Only on that match use debug write 0x800c0fcc 4e525f4f50324100. Let the title time out and inspect in short increments. Reset afterward. This selects OP2A in place of OP1A for one session.
* For scenes, dismiss the introductory prompts with Circle and break with debug until 800d172c in the first room. Save a new temporary state at that callback. Run py -3.11 tools/preview.py 0 then advance with act --fast wait:170. The script checks two signatures and temporarily calls the normal mode transition at 80053a60. Indices 0, 13 and 15 exercised scenes 1, 10B and 11A in 0.1.2. Restore the unmodified checkpoint between runs. Do not save progress from a preview.
* Slot 1 was used in 0.1.1 for item inspection. The flag check at 8005a6b0 passed an inventory pointer in a0. Temporary flags were reverted by restoring the state. Slots 2 and 3 predate scene fixes. Slot 4 is the 0.1.2 room checkpoint. Never reuse these across builds. No general hot reload or offline state decoder has been validated.

## Font simulation

From the project root, run `py -3.11 tools/simulate_font.py` to render the 0.1.15 reference masks directly from the Fusion font. Append `--check` to compare with the archived frames or `--check PATH` for another folder containing tutorial.png, dialogue.png, inventory.png and settings.png. Use the complete first scene dialogue at 1-09D2 and the opening tutorial prompt EXE-9E616. Use the default settings screen and keep the arrow off the labels.

The check first decodes all 70 packed characters and verifies the spacing column. The comparison samples the center of each original scanline in the 512×384 screenshot. It tests black, green and white ink at fixed field coordinates. The difference row shows mismatches in black. It excludes shading, shadow, interpolation and background changes. The simulation previews use plain backgrounds. The test requires the original screenshot dimensions. It does not test timing or real hardware.

## Renderer

The primary hook at 80042e38 consumes two glyph codes per 16-pixel cell. The high bit on the second code resets proportional spacing at line start. The routine at 8009b314 reads an advance and 11 row indices per glyph from 800b0764. It expands rows through the halfword table at 800af368. The 32-byte output at 800af340 is followed by the cursor, last pair, its original position and a spacing flag. Replaying the previous pair draws strokes that crossed a cell boundary. Lookahead fills spare pixels after narrow letters. Code 56 hex is a zero-width pad. As the first code in a run it selects one extra column of spacing. Codes 57 through 5D hex are additional word spaces.

The scene display splits long lines into textured quads. In Scene 1, the first quad starts at x=136 and ends at x=391 exclusive. The next starts at x=392. Build 0.1.14 had ink in column 255 on the second row of 1-09D2. The bit reached the glyph buffer, converted tile and VRAM (last texel at word 1023, row 410) but disappeared from the framebuffer. The scene packer now allocates whitespace at that boundary across timed runs and checks the 20-cell limit. The original GPU commands remain unchanged.

The proportions sheet compares an independent square-pixel rendering with sampled ink masks from the 0.1.13 and 0.1.15 captures. It needs both dialogue.png files. The 4:3 raster requires integer rounding. The layout conserves space on long lines and compressed archives. Japanese cells fall back to the BIOS path. The secondary hook at EXE offset 459ec needs wider testing. The main wrapper uses 16 cells on up to three lines with two cells reserved for leading icons. NRS has a separate 20-cell line check. See work/ui/windows.json for measured rectangles. Choices and battle text limits remain unknown. Texture labels use PAC member IDs and their own dimensions.

## Verified preview paths in 0.1.8

Slot 5 belongs to 0.1.7 and slot 6 to 0.1.8. Both are temporary first-room callbacks. Load the matching slot before each command, then run the emulator for the specified approximate interval.

| Command after py -3.11 tools/preview.py | Fast milliseconds | Result |
| --- | ---: | --- |
| 15 | 300 | Scene 11A. Follow with 640 ms normal speed for Rufrain's second line. |
| 0 ending | 300 | First variant. Wait another 1.6 s for Rimfire. |
| 1 ending | 270 | Second variant with Aria. |
| 2 ending | 108 | Five lines of narration appearing in sequence. |
| 0 card | 180 | No data warning on an empty test card. |
| 1 card | 165 | Save menu. Opened in a preview without normal save point context. Input did not advance file selection. |

The text tile routine at 800787d8 uses EXE arrays at 97d58, 97de0 and 97e68 for x, y and sprite counts. Slot numbers use a separate row at y=48. The endings call 80042e10, one cell at a time, and wrap after 32 cells. English reserves two leading spaces. The narration actually shown on the white screen comes from BADEND/MOJI.PAC.

## 0.1.19 menu and movie check

Run `py -3.11 tools/check_menu_font.py work/playtests/neorude-20261230-155339 76 77` after packaging. The two numbers are the inventory and Normal captures. Keep the pointer off the sampled words. The script checks six fixed regions in 512×384 captures and compares all 254 decoded caption strips with the 12 px simulation. In captions.png the simulation is on the left and a decoded sample on the right. Compare brightness within each cue in pixels.json.
