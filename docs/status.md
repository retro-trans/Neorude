# English coverage at 0.8.0

The patch is partial. [Coverage by ID](coverage.json) tracks source hashes and insertion, with Japanese retained locally in work/source/inventory.json. Of 3,994 candidates, 3,944 have replacements. The count includes duplicates and suspected binary false positives. It excludes movie cues and unrecognized formats. It does not measure how much of a playthrough is in English.

| Resource | Inserted | Scope and remaining work |
| --- | ---: | --- |
| SLPS_008.23 | 1,005 | 910 pointer messages and 95 fixed strings, including combat and continue prompts. |
| AREA overlays | 1,708 | 122 item names and comments repeated in 14 overlays |
| Room interactions | 1,009 | 15 AREA0, 78 AREA1A, one AREA1B, 212 AREA2A, 233 AREA2B, ten AREA3A, 271 AREA4A, 189 AREA4B |
| SCENE PAC | 148 | All recognized text-bearing NRS 0x11 messages across 15 archives. Speaker names included. Five control-only messages retained. |
| CONFIG, TITLE variants and GAMEBASE | 35 | 25 settings, seven title and three field textures |
| Ending text | 28 | Two variants plus five narration strings in DEMO |
| SCENE overlay | 6 | Sample choice and result strings. Reachability unknown. |
| Additional graphics | 5 | Two memory card atlases, two alternate credit sheets and one narration image |
| STR | 7 cues separately | NR_OP2A frames 15 through 268 at 15 fps. End frame exclusive in opening.en.json. |

## Outstanding work

The 50 unchanged scanner hits are short binary sequences in AREA overlays (11), BATTLE (28), DEMO (7), MOVIE (1) and SCENE (3). They resemble machine instructions and padding. Leave them untouched unless a runtime reference proves otherwise. Exact IDs appear as false in coverage.json. The scanner cannot rule out further text in the unparsed members listed in archive.json, embedded artwork, or unrecognized script formats. Internal development menus, diagnostic strings, and the original PS1 memory card title have been left alone. Unverified credits include romanizations of personal names.

There has been no complete route or editorial sign-off. In particular, check contextual wording of the short fixed-width comments, the item icon actions and the Law of Earth riddle, the voices and names in work/glossary/en.json, and any late-game branching. Some compressed dialogue is deliberately terse. The five DEMO narration strings also have a rendered equivalent in MOJI. Insertion does not prove that a given copy is displayed.

## Playtesting

Version 0.8.0 carries forward the 0.1.19 game content for the first public release.

* [Opening expedition](../work/playtests/neorude-20261230-155339/report.md) cleared on 0.1.18. Version 0.1.19 changed the movie compression and caption alignment. Six menu samples and all 254 decoded subtitle masks matched on 0.1.19. The second cue has lower contrast. Verify CONFIG texture placement, card slots and movie playback on real hardware.

* 0.1.15 checked [Scene 1](../work/ui/fusion-0.1.15/dialogue.png) via the RAM preview and reached the field tutorial, inventory and settings from boot. All seven [ink masks](../work/ui/fusion-0.1.15/comparison.png) matched. The second line grew from 241 to 304 ink columns. See the [square-pixel reference](../work/ui/fusion-0.1.15/proportions.png). Other scenes passed packing checks. Test the new MIPS renderer on hardware for timing, cell carry, long lines and the secondary window path.
* 0.1.14 exposed a missing pixel at the 256-column boundary on two captures. See docs/debug_tools.md for the diagnosis.

* 0.1.13 uses the 12 px Fusion Pixel strike for the variable-width renderer. Capitals occupy nine rows and lowercase x-height is six. Verified all 70 packed glyphs and [seven sample masks](../work/ui/fusion-0.1.13/comparison.png) against their reference. The tutorial, inventory and settings were reached from boot. [Scene 1](../work/ui/fusion-0.1.13/dialogue.png) used a temporary RAM preview. No changes to the menu textures or movie font in this build.

* 0.1.12 uses wider columns from the Fusion 10 px strike to compensate for 512×224 displayed at 4:3. Narrow texture slots use native strikes when necessary. [Seven simulated lines and samples](../work/ui/fusion-0.1.12/comparison.png) matched on the binary ink mask. Tutorial and inventory were reached from boot. Scene 1 used the isolated RAM preview. Both bindings pages were inspected. The [decoded movie sample](../work/ui/fusion-0.1.12/movie.png) was reviewed visually. Movie compression reached a peak quantizer multiplier of 1.6. Card and credit textures were checked offline only in this build.

* [0.1.11 font samples](../work/ui/fusion-0.1.11/) include a fresh tutorial, inventory, both settings tabs and the missing-OK warning in DuckStation. The two-line scene was selected with the RAM preview tool. The movie sample was decoded with FFmpeg. Original HUD artwork and BIOS glyphs are unchanged. Dialogue uses the 12 px strike except W, whose nine ink columns exceed the renderer limit. Its 10 px version is extended vertically to cap height. Parentheses use the full 11 rows. Narrow labels can use the smaller native strikes.

* Builds 0.1.0 through 0.1.2 covered tutorial, inventory, settings, pause, battle entry, three item comments and scene previews 1, 10B and 11A. Item flags were temporarily set in RAM. See work/ui for evidence.
* 0.1.4 previewed NR_OP2A in the actual movie decoder by temporarily changing the selected file in RAM. Checked cues 2, 4, 7 and clearance. The cue file uses the original frame numbers. Skip, game pause, replay and natural route timing are unverified. Review of TECNO, NR_OP1A and NR_OP1B did not identify dialogue. Incidental signs may remain. A speech detector screened 21 channels of SCENE_A, B1 and B2. Both flagged passages were instrumental on listening. This was a screen, not manual transcription of every channel. To repeat, run tools/xa.py with FFmpeg and tools/speech.py with faster-whisper.
* Builds 0.1.5 through 0.1.7 covered a fresh boot, the entrance, encounter warning, pause, battle, late dialogue and ending previews. The ending previews exposed edge alignment and contrast issues.
* [Local 0.1.10 playtest](../work/playtests/neorude-20261230-130612/report.md) covered defeat, recovery to title, settings, the chest, lever puzzle, Rimtire encounter and entry into the next ruins. A normal save and reload remains untested.
* 0.1.8 reached the first room from a fresh boot. Its scene preview covered 11A, both ending dialogue variants and the high-contrast narration. The empty-card load error and four empty save slots rendered in English. The direct preview did not respond to file selection. A save and reload through a normal save point, branching, full credits and uninterrupted playthrough remain unverified. No existing save was overwritten.

## Integrity and hardware

The 4,134,850-byte xdelta reproduced the intended BIN from the original. The audit compared all 171,906 raw sectors, including 2,695 changed sectors. Expected data was regenerated using the same packers, so this is a consistency check. The movie decoder comparison verified the upper 192 lines. Audio sectors were retained.

No physical PS1 test. The BIN length, sector layout, file sizes and packed slot bounds are fixed. Changed Mode 2 Form 1 sectors have regenerated EDC/ECC. Risks include decompressed scene buffer sizes, undetected pointers into reused storage, variable-width spacing in secondary windows, recalculated room text dimensions, MDEC timing and overscan. The SCENE classifier handles observed underscore commands. Other command syntax could conflict with English glyphs. No debug preview code is shipped.
