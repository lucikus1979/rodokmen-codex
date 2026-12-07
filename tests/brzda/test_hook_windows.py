"""Hook hlídače na Windows: do .codex/hooks.json jde plná cesta k Pythonu, ne „python“ z PATH.

Hooky Codexu běží s jiným PATH než příkaz, kterým se projekt aktualizoval – „python“ tam může vést na nefunkční
zástupce z Microsoft Store (WindowsApps) a hlídač by se tiše nespustil. Test napodobí Windows (os.name, shutil.which).
Z kořene repozitáře:
  python3 -I tests/brzda/test_hook_windows.py .agents/skills/rodokmen
"""
from pathlib import Path
import base64
import os, shutil, sys

DEFAULT_SKILL = Path(__file__).resolve().parents[2] / ".agents" / "skills" / "rodokmen"
SKILL = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_SKILL
sys.path.insert(0, str(SKILL / "tools"))
import novy_projekt  # noqa: E402

vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)}", flush=True)


puvodni_name, puvodni_which = os.name, shutil.which
try:
    novy_projekt.os.name = "nt"
    for v_path in ("C:/Users/x/AppData/Local/Programs/Python/Python312/python.exe",
                   "C:/Users/x/AppData/Local/Microsoft/WindowsApps/python.exe", None):
        novy_projekt.shutil.which = lambda _n, v=v_path: v
        h = novy_projekt.hook_hlidace()
        ps = base64.b64decode(h["commandWindows"].split()[-1]).decode("utf-16-le")
        check(f"Windows, python v PATH = {v_path}: plná cesta k Pythonu aktualizace",
              sys.executable in ps and "-I -X utf8" in ps and "--codex" in ps, h)
finally:
    novy_projekt.os.name, novy_projekt.shutil.which = puvodni_name, puvodni_which

print(f"\n{sum(vysledky)} z {len(vysledky)} správně")
sys.exit(0 if all(vysledky) else 1)
