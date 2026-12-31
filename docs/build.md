# Building and editing Neorude

Put a clean SLPS-00823 game disc BIN at the project root. Match the checksum in the [README](../README.md). No BIOS or emulator is needed for building.

## Reproduce

Run in PowerShell 7 with one source BIN at the root. Use Python 3.11 with assertions enabled, FFmpeg and xdelta3. The build reads MPEG tables from [FFmpeg n7.1](https://github.com/FFmpeg/FFmpeg/blob/n7.1/libavcodec/mpeg12data.c). Keep that source local.

~~~powershell
py -3.11 -m pip install pillow==13.0.0 numpy==2.4.6 keystone-engine==0.9.2
New-Item -ItemType Directory -Force work/source,work/output,docs
$env:PYTHONIOENCODING='utf-8'
py -3.11 tools/disc.py
py -3.11 tools/inspect_disc.py
py -3.11 tools/records.py
py -3.11 tools/scenes.py
py -3.11 tools/movies.py
Invoke-WebRequest https://raw.githubusercontent.com/FFmpeg/FFmpeg/n7.1/libavcodec/mpeg12data.c -OutFile work/source/mpeg12data.c
if ((Get-FileHash work/source/mpeg12data.c).Hash -ne 'E4978317D2AE308E6326B18151436ABC977037F3A86D229A43E38718F45C8AE3') { throw 'Unexpected MPEG tables' }
# Edit the English files after extraction, then validate and pack.
py -3.11 tools/strip_jp.py
py -3.11 tools/package.py
py -3.11 tools/verify_video.py
py -3.11 tools/audit.py
py -3.11 tools/delta.py
~~~

The last command also accepts the absolute path to xdelta3.exe. Keep raw material, generated records and reference files in work/source. Edit the English JSON in work/translation/en and terminology in work/glossary. See [coverage](status.md) and [debugging](debug_tools.md).

## Editing

Keep the record keys, control codes and speaker separators intact. Use the glossary when comparing the translation with the original, then check voice and clarity and proofread the final text in context. Inspect an individual source record locally with `py -3.11 tools/audit.py EXE-9E568`. For an extracted scene use `py -3.11 tools/show_scene.py 1`. Never add the source text to Git.

Check the rebuilt image with the commands above and start a fresh session from the generated CUE. Check line wrapping, button hit areas and scene transitions. The optional RAM preview needs a separate DuckStationAI setup. Keep its files and saves local.
