from pathlib import Path
import shutil
base=Path('E:/Emu/DuckStationAI')
dst=Path('work/source/duck')
if dst.exists():raise SystemExit('Existing profile')
dst.mkdir()
for name in ['bridge.py','duck.py','debugger.py']:
    (dst/name).write_text((base/name).read_text(encoding='utf8').replace('DuckStationAI_Private_01','Neorude_00823_private').replace('24681','24823'),encoding='utf8')
shutil.copytree(base/'portable',dst/'portable',ignore=shutil.ignore_patterns('cache','memcards','screenshots','savestates','*.log','playtime.dat','videos','textures','gamesettings','cheats','patches'))
p=dst/'portable/settings.ini'
s=p.read_text(encoding='utf8')
assert 'Backend = Null' in s and 'OutputMuted = true' in s
p.write_text(s.replace('24681','24823').replace('[Audio]','[Audio]\nOutputVolume = 0'),encoding='utf8')
