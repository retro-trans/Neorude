# Neorude playtest, December 30
English 0.1.8 on Japanese PlayStation SLPS-00823, pressing unknown. BIN SHA256 8f9719b3a95092542a283150f5fc26801f1c1be81b0209004e3fb79674a7c5de. DuckStation 0.1-13282 on the isolated Neorude desktop. Null audio, mute on, volume zero. Existing slots 1 through 6 reserved. Fresh boot.

    py -3.11 work/source/duck/duck.py start --debug --wait 100 "work/output/Neorude EN 0.1.8.cue"

D-pad points, Circle clicks, Triangle opens items, Start pauses. Check boot and title, tutorial, field, heroes, inventory, options, combat, defeat and recovery, rewards and save points. Record new objectives and unlocks as they appear. See route.log for serial actions and screenshots.json for the gallery.

## 0.1.8 route

- 1 to 10. Cold boot, title, field and initial click instructions. No main menu appeared before the first game on the empty card. Start toggled pause on and off (11).
- 12 to 24. Empty inventory, two binding pages, cursor style change, duplicate bindings, restore Default, EXIT, Triangle return, R1 through all heroes and Square views. The first and third speed settings were not changed during this pass.
- 25 to 34. Slime warnings, wall plaque, three-line help, command cycling, critical HP, knockout and defeat. 35 and 41 reproduce B01. Continue on an empty memory card (36 to 37) returned to title. Selecting Start near the label center reached the tutorial again (38 to 40).
- Checkpoints 7 field, 8 battle, 9 post-defeat menu. Use the old build only with these. The only loss assist wrote 1 to current HP for all three heroes at 801ccfc4, 801cd0c4, 801cd1c4 in slot 8. Maximum values and enemies stayed intact. No invincibility. A repeat at 630 ms fast already reached title. The 235 ms repeat captured the same detached suffix.

## Defect log

B01. The formatted leader name and possessive were encoded as separately aligned cells. Even the initial name length forces padding for Til, independent of HP. Changed TEXT-03CBA in work/translation/en/text.en.json to give the natural word boundary needed after the name.

B02. In Triangle > Settings, the normal and battle tabs and the Attack and Defend mappings used much shorter text than neighboring labels. The font fitter reduced height to fit the 32-pixel tile. tools/ui.py now scales just the horizontal dimension of those four bitmaps. Both issues predate the loss test or have a data-level explanation independent of it.

## Replay on 0.1.9

Cold boot from the rebuilt CUE, SHA256 d96f8d6293c3e306e3afe0e67db86aa7ad5d1ab97590250060738cbb8e332731. No assists. Images 42 to 46 show the tutorial and B02 retests. The Normal, Battle, Attack and Defend labels are taller. On the Battle page change Circle from OK to Attack, then Defend. Click EXIT with no OK binding to trigger B03. Screens 47 to 49 show a transparent message on top of the control names twice. The source of the transparency is zero-valued TIM palette index 5. Changed the panel to opaque index 4 in tools/ui.py and aligned the English message with OK in work/translation/en/ui.en.json. The defeat retest is deferred to the next cold boot.

## Replay on 0.1.10

The boot log confirmed Neorude EN 0.1.10.cue. BIN SHA-256 56ba67feeb6d5d4c49472e2f1afecb791d3bdfd641174d231097452ba40d0b53. Use the launch command above with the new version. The 4,221,090-byte xdelta rebuilt the same disc. Sector audit and movie comparison passed. The patch changes 2,688 sectors. Build ID in tools/package.py. [Offline gallery](index.html) · [Image list](screenshots.json) · [Inputs](route.log). Fast waits are host milliseconds and vary with load.

### Fix verification

- B02 passed at 51–54 following a cold boot. B03 passed at 55 with the same missing OK binding. The black panel masks the controls under both lines. Default restored OK at 56. No assists in Settings.
- B01 passed at 63. After a fresh start, slot 7 at 60 had 74, 40 and 59 HP. Reducing all three to 1 still produced a victory at 61. Reloaded slot 7, repeated the three current-HP writes and switched all three to defense with Triangle and R1 (62). A 300 ms fast wait caught “Til and allies fell.” The leader retains its fixed-width space. Continue and Start returned at 64. No old build state was used.
- Reloaded the untouched battle checkpoint before both escape and victory. No HP edits, freezes or other assists on the progression route. No real hardware test. The fixes use text, palette and bitmap edits within existing assets.

### Milestones and menu checklist

1. Slime and recovery. Start in combat, Cross, Triangle command cycle and R1 hero change (65–67). Cross opened no separate skill menu. All three wings returned to field with 0 EXP (68). Reloading and attacking yielded 60 EXP (69), empty inventory (70) and the stained-glass hall (71). False door, warning, knockdown and Rule 5 at 72–75. A second encounter took Til to 120 EXP (76–77).
2. Corridor treasure. Square exposed the far chest (78). Opening it gave Til 400 EXP and the hat (79–80). Examined it with all three heroes (81–83), clicked Back, then received the empty response (84). Inventory uses a single grid with Settings and Back. No additional scrolling or status page appeared.
3. Statue puzzle and exit. Read the portrait tutorial (85–87), switched by portrait and tried the far right lever with each hero (88–92). Aria translated the tablet (93). Matched the statues (94) by lowering 5, 4, 3 and 2 from the left with Til. Door opened, Til reached level 2 at 1,720 EXP, and the level tutorial and next chamber appeared (95–100).
4. Follow-through. Crystal, boulder, reunion and Rimtire (101–108). Flee icons were crossed out in this fight. After combat the counter scene and subtitled movie ran through to the next ruins with full HP and 1,910 EXP for Til (109–113). Hat retained (114). Rechecked Settings (115–119) and continued into the dark passage (120–126). Aria gained 500 EXP for lighting the way. Clicking the chest across the gap identified it without opening it. The inventory still had the same controls.

### Boundaries and resume

- Speeds 1, 4 and 5 exercised (57–59, 115–117). Default on the controls page left speed at 5. Holding Up at the limit can put the arrow outside the visible frame (118). Moving down brought it back and selecting 3 directly restored speed (119). No hang. Edge visibility remains unclassified pending a comparison with the original disc and uncropped output.
- No normal save point or occupied file appeared through the entrance of the dark passage. Only empty-card Continue was tested. Saving, overwrite, successful Continue, later skills and areas beyond the gap remain unverified. No claim of complete dialogue or full-game coverage.
- DuckStation stopped. The isolated card and state files survive shutdown. No in-game progress save was made. Under checkpoints, v018 files belong only to 0.1.8. For 0.1.10 the v0110 copies are 7 pre-loss, 8 first victory, 9 before the wall switch and 10 after the hat. Final live slots and final-* copies are 7 dark passage, 8 before crystal, 9 before last lever and 10 new ruins entrance. Resume with 0.1.10 and load 7. Earlier slots 1–6 left intact.
