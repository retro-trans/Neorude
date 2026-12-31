# Neorude — translation project

An English fan translation of *Neorude* for the original PlayStation. The patch supports the Japanese game disc (Disc 1, **SLPS-00823**). Disc 2 and the later reissue are outside this build.

## Contribute

Help proofread the English, test later areas or check the patch on a real PlayStation. Share the location, active character, patch version and a screenshot on [Discord](https://discord.gg/nZBZfTDfCP) or [GitHub Issues](https://github.com/retro-trans/Neorude/issues). Please keep disc images and original scripts private.

## Play it

[English patch v0.8.0](https://github.com/retro-trans/Neorude/releases/tag/v0.8.0) covers dialogue, menus, items and opening movie subtitles. Translation and testing are still in progress.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), refresh the catalog, open **Automatic**, select the original BIN, choose Neorude English 0.8.0 and write to a new BIN. Keep your original intact.

| Original | Full patch |
| --- | --- |
| Japanese PS1 SLPS-00823, single-track MODE2/2352 BIN | [Neorude-English-v0.8.0.xdelta](https://github.com/retro-trans/Neorude/releases/download/v0.8.0/Neorude-English-v0.8.0.xdelta) |

For manual installation, use xdelta3 with the clean game disc. Both BIN files should be 404,322,912 bytes.

~~~powershell
xdelta3 -d -s "Neorude (Japan) (Disc 1) (Game Disc).bin" Neorude-English-v0.8.0.xdelta Neorude-English-v0.8.0.bin
Get-FileHash Neorude-English-v0.8.0.bin -Algorithm SHA256
~~~

| BIN | SHA-256 |
| --- | --- |
| Original | `aad7909be500372d7050df026e28d688e55fb7fb5303b34bd61000a51bd25ef9` |
| English | `b8666d0838e7393a27d0c7c264f0b0645a7198536f2b02dca9785dc89d0ddfc2` |

With either method, save the new BIN as `Neorude-English-v0.8.0.bin` and put [the matching CUE](https://github.com/retro-trans/Neorude/releases/download/v0.8.0/Neorude-English-v0.8.0.cue) beside it. Open the CUE in your emulator and use 4:3. Start fresh. Old emulator states contain earlier code, and memory-card save compatibility is unverified.

## Check the translation

After [extracting your disc](docs/build.md), run `py -3.11 tools/show_scene.py 1` to see the original scene by ID. Compare the IDs with [the English dialogue](work/translation/en/scenes.en.json). Use the [opening expedition report](work/playtests/neorude-20261230-155339/report.md) to check how the text fits on screen.

## Translate it

Follow the [build and editing guide](docs/build.md) to extract the disc and prepare the movie tables. Edit the English values in [work/translation/en](work/translation/en/) and preserve the record keys. Then run the following from the repository root.

~~~powershell
py -3.11 tools/strip_jp.py
py -3.11 tools/package.py
py -3.11 tools/verify_video.py
py -3.11 tools/audit.py
py -3.11 tools/delta.py
~~~

## What is here

| Path | Purpose |
| --- | --- |
| [tools](tools/) | Disc reader, script and graphics packers, movie encoder and verification scripts |
| [work/glossary](work/glossary/) | Character names, terminology and voice notes |
| [work/translation/en](work/translation/en/) | English records and timed captions |
| [work/ui](work/ui/) | Font simulations and captured text samples |
| [work/playtests](work/playtests/) | Test routes, screenshots and reports |
| [docs](docs/) | [Coverage](docs/status.md), build steps and [debugging notes](docs/debug_tools.md) |

## Using these tools

Use PowerShell 7, Python 3.11 with assertions enabled, FFmpeg and xdelta3. The [guide](docs/build.md) lists the Python dependencies and the source table checksum. The build reads the included Fusion Pixel fonts directly. Test a fresh boot with the CUE in `work/output/`.

## Do not sell this

Supply your own game disc. Noncommercial forks and further translations are welcome with credit. The original code uses PolyForm Noncommercial 1.0.0. The English text, documentation and patches use CC BY-NC 4.0. See [the license and exceptions](LICENSE.md).

## Credits

- **pow** — project lead.
- **TakWolf and contributors** — [Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font) and [font license](tools/fonts/OFL.txt).
- **FFmpeg** — MPEG reference tables and movie checks. **DuckStation** — emulator testing. **xdelta3** and **Retro Trans** — patch creation and installation.
- **Codex** assisted with translation, tools and playtesting. The [Japanese cover](https://psxdatacenter.com/games/SLPS-00823.html) appears in the repository preview.

## Status

The scanner found 3,994 candidates and the patch replaces 3,944. The remaining 50 look like binary data. These counts include repeated records and exclude the seven movie cues. They cannot establish full story coverage. Human proofreading is still needed.

The opening expedition was cleared in DuckStation on 0.1.18. The follow-up movie fix was checked on 0.1.19, which has the same game content as 0.8.0. The second subtitle is slightly dimmer. Later stages and physical hardware still need testing. See the [changelog](CHANGELOG.md).
