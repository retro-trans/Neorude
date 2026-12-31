# Neorude opening dungeon playtest

Japanese SLPS-00823 with the English patch. One stage from fresh start through the first expedition and its movie. DuckStation 0.1-13282 on the private desktop with Null output, mute and volume zero. Run command from the project root with the matching build number.

    py -3.11 work/source/duck/duck.py start --debug --wait 100 "work/output/Neorude EN 0.1.19.cue"

Circle selects, Triangle opens inventory, Square changes view and R1 changes hero. Test title, tutorial, pause, inventory, Settings tabs and warning, loss and recovery, chest and item, lever puzzle, crystal, battle, movie and next field. Log exact inputs in route.log. Fast wait timings vary with load.

## Result

One stage cleared on 0.1.18 from a fresh boot. The final 0.1.19 disc has the same executable, TITLE, TITLE0, TITLE1, CONFIG, CARD and GAMEBASE files by direct byte comparison. Replayed its revised movie via the temporary OP2A selector in docs/debug_tools.md. Reset and rechecked inventory, settings and combat. The complete expedition was not repeated after the movie-only change.

[Gallery](index.html) · [83 original frames](screenshots.json) · [Inputs](route.log) · [Pixel results](pixels.json) · [Simulated and decoded captions](captions.png)

## Route and coverage

- 1–4 previewed settings in 0.1.16. Frames 5–23 cover 0.1.17 tutorial, pause, empty inventory, Normal and Battle controls, Attack and Defend assignments, missing OK warning, Defaults, Exit, field help and combat.
- 24–26 and 32–34 cover defeat and Continue with no save. The warning returned to the title. 27–31 and 35–36 show the fresh 0.1.18 route and restoration of slot 8 before combat. Party HP was 80, 40 and 65. The two slimes yielded 60 EXP.
- 37–45 cover the spellbook chest, inventory help, Til and Aria descriptions, corridor and levers. Til’s portrait reaches the Settings border during the popup without hiding the word. The larger description covers the top buttons until dismissed. 46–52 cover the middle four switches down, 1,860 EXP, level 2, three help panels and the crystal trap.
- 53–57 cover Rimfire and the boss with escape disabled. Lost once and retried from slot 10 using Cross. Normal stats for the successful route. 58–67 show the natural movie transition and the next ruins with Til at level 3, 2,050 EXP and the book still in inventory.
- 68–73 show the 0.1.19 cold-boot movie check. 74–83 cover normal startup after reset, inventory, settings, flee, pause and battle. Only deliberate loss tests used temporary 1 or 0 HP. The final retries yielded an escape and two wins. No loss-test state was used to clear the stage. The emulator was stopped and original state slots restored.

## Defects and verification

- B01. After a defeat and again after the empty-card warning, 0.1.17 displayed serif options despite changes to TITLE.SPA. Added the TITLE0 copies to the packer, plus TITLE1 extras. Verified both labels on 0.1.18 after two defeats and a Continue round trip (32, 34, 56). Final title verification is by binary comparison.
- B02. Til’s second cue flickered during natural playback (59–61). The old encoder changed gain per frame. Compare [old decode](018-captions.png) and [old measurements](018-pixels.json). Shifted captions by two source rows to align with 8-row blocks and fixed gain per cue. Final samples 70–71 and the full decode show stable brightness. The second cue is slightly dimmer. All seven thresholded masks matched in all 254 frames. Top 192 picture rows unchanged. Six menu masks at 76–77 matched at fixed coordinates.
- Changed tools/ui.py, build.py, graphics.py, strmovie.py, package.py, audit.py, check_menu_font.py and work/translation/en/ui.en.json. The xdelta reproduced the audited 0.1.19 image. See CHANGELOG.md and docs/debug_tools.md.

## Limits

No physical console check. Verify the expanded CONFIG texture coordinates and card atlas on hardware. Some card strings still have to fit narrow fixed slots. No populated card load, save, optional corridor chest, title extras or later stages tested. The post-defeat title exposed only Continue and Start. No changes to HUD art or logos.
