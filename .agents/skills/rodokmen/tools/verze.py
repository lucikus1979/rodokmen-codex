#!/usr/bin/env python3
"""Verze Codex skillu a projektu. Původní autor: Jindřich Šaršon, MIT.

python -I -X utf8 tools/verze.py [projekt] [--skill CESTA] [--offline] [--upstream]
  --aktualizovat-projekt  výslovně spustí novy_projekt.py z vybrané kopie našeho skillu.
Nic nestahuje ani neinstaluje kromě metadat vydání. Fork a upstream se nikdy automaticky neslučují.
"""
import argparse, hashlib, json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path

ID = "rodokmen-codex"
REPO = "lucikus1979/rodokmen-codex"
UPSTREAM = "sarsonj/rodokmen-skill"
SKILL = Path(__file__).resolve().parents[1]
URL = os.environ.get("RODOKMEN_VERZE_URL", f"https://api.github.com/repos/{REPO}/releases/latest")
CACHE_ROOT = Path(os.environ.get("RODOKMEN_CACHE") or os.environ.get("LOCALAPPDATA") or Path.home()/".cache")
CACHE = CACHE_ROOT / "rodokmen_verze.json"
DEN = 24 * 3600


def cislo(value):
    if not isinstance(value, str):
        return None
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", (value or "").strip())
    return tuple(map(int, m.groups())) if m else None


def cti(path):
    try:
        return Path(path).read_text(encoding="utf-8-sig").strip()
    except OSError:
        return None


def data(path):
    try:
        result = json.loads(cti(path) or "{}")
        return result if isinstance(result, dict) else {}
    except ValueError:
        return {}


def nas_skill(path):
    path = Path(path).expanduser().resolve()
    return cislo(cti(path/"VERZE")) is not None and data(path/"PUVOD.json").get("id") == ID


def nainstalovany(projekt_dir, explicit=None):
    """Přesná volba, lokální registrace, projektová instalace, předci, uživatelský skill. Nikdy registr Claude."""
    selected = explicit or os.environ.get("RODOKMEN_SKILL")
    if selected:
        path = Path(selected).expanduser().resolve()
        return (cti(path/"VERZE"), path) if nas_skill(path) else (None, None)
    candidates = []
    if projekt_dir:
        project = Path(projekt_dir).resolve()
        registered = data(project/".rodokmen"/"instalace.json").get("skill_path")
        if isinstance(registered, str):
            candidates.append(Path(registered))
        candidates.extend(p/".agents"/"skills"/"rodokmen" for p in (project, *project.parents))
    candidates += [Path.home()/".agents"/"skills"/"rodokmen",
                   Path(os.environ.get("CODEX_HOME") or Path.home()/".codex")/"skills"/"rodokmen"]
    for path in candidates:
        if nas_skill(path):
            path = path.resolve()
            return cti(path/"VERZE"), path
    return None, None


def github(url=URL, cache=None):
    """Cache je vázaná na přesnou URL, včetně negativní odpovědi. Fork/upstream se nepomíchají."""
    cache = Path(cache or CACHE)
    previous = data(cache)
    age = time.time() - previous.get("cas", 0) if isinstance(previous.get("cas", 0), (int, float)) else DEN
    if previous.get("url") == url and 0 <= age < DEN:
        return previous.get("verze") if cislo(previous.get("verze")) else None
    version = None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": ID, "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=8) as response:
            tag = json.load(response).get("tag_name", "")
        if isinstance(tag, str) and cislo(tag):
            version = tag.lstrip("v")
    except Exception:
        pass
    try:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({"cas": time.time(), "url": url, "verze": version}), encoding="utf-8")
    except OSError:
        pass
    return version


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projekt", nargs="?", type=Path)
    parser.add_argument("--skill", type=Path)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--upstream", action="store_true")
    parser.add_argument("--aktualizovat-projekt", action="store_true")
    args = parser.parse_args(argv)
    project = args.projekt.expanduser().resolve() if args.projekt else None
    if project and not project.is_dir():
        print("CHYBA: složka projektu neexistuje.")
        return 2 if args.aktualizovat_projekt else 0
    explicit = args.skill or os.environ.get("RODOKMEN_SKILL")
    if explicit or not nas_skill(SKILL):
        installed, source = nainstalovany(project, explicit)
    else:
        installed, source = cti(SKILL/"VERZE"), SKILL
    project_version = cti(project/".skill_verze") if project else None
    origin = data(source/"PUVOD.json") if source else {}
    project_origin = data(project/".skill_puvod.json") if project else {}
    latest = None if args.offline else github()
    print(f"Skill (nainstalovaný): {installed}")
    print(f"Fork: https://github.com/{REPO}; původní autor Jindřich Šaršon (MIT)")
    if project:
        print(f"Projekt: {project_version or 'bez .skill_verze'}")
    print(f"GitHub (nejnovější vydání forku): {latest or 'nezjištěno'}")
    if args.upstream:
        upstream_url = os.environ.get("RODOKMEN_UPSTREAM_URL", f"https://api.github.com/repos/{UPSTREAM}/releases/latest")
        cache = CACHE_ROOT/("upstream_" + hashlib.sha256(upstream_url.encode()).hexdigest()[:16] + ".json")
        upstream = None if args.offline else github(upstream_url, cache)
        print(f"Upstream {UPSTREAM}: {upstream or 'nezjištěno'} (jen informace; nepřepisuje Codex fork)")
    s, p, g = cislo(installed), cislo(project_version), cislo(latest)
    revision = origin.get("port_revision", 0)
    old_revision = project_origin.get("port_revision", 0)
    revision = revision if isinstance(revision, int) else 0
    old_revision = old_revision if isinstance(old_revision, int) else 0
    foreign = project_origin.get("id") not in (None, ID)
    newer = bool(project and s and ((p and p > s) or (p == s and old_revision > revision)))
    update = bool(project and s and not newer and not foreign and
                  (not p or s > p or old_revision < revision or not project_origin))
    if not s:
        status = "SKILL_NEZJISTEN"
        print("→ SKILL_NEZJISTEN: vyberte Codex skill přes --skill CESTA; Claude instalace se nepoužívají.")
    elif foreign:
        status = "JINY_PUVOD"
        print("→ JINY_PUVOD: projekt patří jinému forku; automatickou aktualizaci odmítám.")
    elif newer:
        status = "PROJEKT_NOVEJSI"
        print("→ PROJEKT_NOVEJSI: projekt vznikl novější verzí nebo revizí portu; projekt neměním.")
    elif g and g > s:
        status = "NOVA_VERZE_SKILLU"
        print(f"→ NOVA_VERZE_SKILLU: vyšla {latest}; aktualizujte svou kopii z https://github.com/{REPO}.")
        print("Původní upstream se neslučuje automaticky. Projekt aktualizujte až z vybrané novější kopie Codex skillu.")
    elif update:
        status = "AKTUALIZUJ_PROJEKT"
        print(f'→ AKTUALIZUJ_PROJEKT: python -I -X utf8 "{source / "tools" / "novy_projekt.py"}" "{project}"')
    else:
        status = "AKTUALNI"
        print("→ AKTUALNI")
    if args.aktualizovat_projekt:
        if not project or status in ("SKILL_NEZJISTEN", "JINY_PUVOD", "PROJEKT_NOVEJSI", "NOVA_VERZE_SKILLU"):
            print("Aktualizace odmítnuta: vyberte správný projekt a aktuální Codex skill.")
            return 2
        if update:
            generator = source/"tools"/"novy_projekt.py"
            if not generator.is_file():
                print("Aktualizace odmítnuta: vybrané kopii chybí generátor.")
                return 2
            return subprocess.run([sys.executable, "-I", "-X", "utf8", str(generator), str(project)]).returncode
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
