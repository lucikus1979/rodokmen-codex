"""Offline integrační testy generátoru, revizí portu a nativního hooku Codexu. Jen umělé projekty a localhost."""
import base64, importlib.util, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SKILL = REPO / ".agents" / "skills" / "rodokmen"
PY = [sys.executable, "-I", "-X", "utf8"]


def load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL / "tools" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CodexProject(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="rodokmen_codex_")
        self.root = Path(self.tmp.name)
        self.project = self.root / "Rodina Černých a O'Neil"
        self.env = dict(os.environ, RODOKMEN_VERZE_URL="http://127.0.0.1:9/no", SLUSNE_STAV=str(self.root/"state"))

    def tearDown(self):
        self.tmp.cleanup()

    def generate(self, *args, good=True):
        r = subprocess.run(PY + [str(SKILL/"tools/novy_projekt.py"), str(self.project), *args],
                           capture_output=True, encoding="utf-8", env=self.env, cwd=self.root)
        if good:
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        else:
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def read(self, rel):
        return (self.project/rel).read_text(encoding="utf-8")

    def test_complete_project(self):
        self.generate()
        self.assertIn("rodokmen:start", self.read("AGENTS.md"))
        self.assertFalse((self.project/".claude").exists())
        self.assertFalse((self.project/"CLAUDE.md").exists())
        private_skill = self.project/".agents/skills/rodokmen"
        for rel in ("SKILL.md", "LICENSE", "VERZE", "PUVOD.json", "tools/novy_projekt.py", "reference/metodika.md", "template/web/package.json"):
            self.assertEqual((private_skill/rel).read_bytes(), (SKILL/rel).read_bytes(), rel)
        self.assertIn("Jindřich Šaršon", (private_skill/"LICENSE").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(self.read(".skill_puvod.json"))["id"], "rodokmen-codex")

    def test_update_preserves_data_and_custom_instructions(self):
        self.generate()
        original = self.read("AGENTS.md")
        (self.project/"AGENTS.md").write_text("# Moje pravidla\n\n" + original + "\n# Moje závěrečné pokyny\n", encoding="utf-8")
        data_file = self.project/"data/udaje_od_rodiny.md"
        data_file.write_text("Smyšlený žijící Jan Test, rok 1980.\n", encoding="utf-8")
        self.generate()
        after = self.read("AGENTS.md")
        self.assertTrue(after.startswith("# Moje pravidla\n"))
        self.assertTrue(after.endswith("# Moje závěrečné pokyny\n"))
        self.assertEqual(after.count("<!-- rodokmen:start -->"), 1)
        self.assertEqual(data_file.read_text(encoding="utf-8"), "Smyšlený žijící Jan Test, rok 1980.\n")

    def test_legacy_instructions_migrate_without_modifying_original(self):
        self.project.mkdir()
        (self.project/"CLAUDE.md").write_text("Moje původní rodinná pravidla.\n", encoding="utf-8")
        self.generate()
        self.assertIn("Moje původní rodinná pravidla.", self.read("AGENTS.md"))
        self.assertEqual(self.read("CLAUDE.md"), "Moje původní rodinná pravidla.\n")

    def test_existing_agents_not_replaced(self):
        self.project.mkdir()
        (self.project/"AGENTS.md").write_text("Soukromá pravidla uživatele.\n", encoding="utf-8")
        self.generate()
        self.assertTrue(self.read("AGENTS.md").startswith("Soukromá pravidla uživatele.\n"))

    def test_custom_change_inside_managed_block_is_preserved(self):
        self.generate()
        before = self.read("AGENTS.md").replace("# Soukromý rodinný projekt", "# Moje vlastní rodinné pokyny")
        (self.project/"AGENTS.md").write_text(before, encoding="utf-8")
        r = self.generate()
        self.assertIn("POZOR", r.stdout)
        self.assertEqual(self.read("AGENTS.md"), before)
        self.assertTrue((self.project/"pracovni/AGENTS.rodokmen-navrh.md").is_file())

    def test_custom_powershell_helper_is_not_overwritten(self):
        self.generate()
        helper = self.project/"nahled.ps1"
        helper.write_text("# Moje lokální změna\n", encoding="utf-8")
        self.generate()
        self.assertEqual(helper.read_text(encoding="utf-8"), "# Moje lokální změna\n")
        self.assertTrue((self.project/"pracovni/nahled.ps1.navrh").is_file())

    def test_corrupt_agents_markers_do_not_destroy_instructions(self):
        self.generate()
        old = self.read("AGENTS.md").replace("<!-- rodokmen:end -->", "")
        (self.project/"AGENTS.md").write_text(old, encoding="utf-8")
        self.generate(good=False)
        self.assertEqual(self.read("AGENTS.md"), old)

    def test_hooks_merge_disable_and_remain_disabled(self):
        self.project.mkdir()
        (self.project/".codex").mkdir()
        other = {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo other"}]}
        (self.project/".codex/hooks.json").write_text(json.dumps({"description": "mine", "hooks": {"PreToolUse": [other]}}), encoding="utf-8")
        self.generate()
        hooks = json.loads(self.read(".codex/hooks.json"))
        self.assertEqual(hooks["description"], "mine")
        self.assertIn(other, hooks["hooks"]["PreToolUse"])
        self.assertEqual(len(hooks["hooks"]["PreToolUse"]), 2)
        # Cizí handler může být i uvnitř naší skupiny, nikoli jen vedle ní.
        shared = {"type": "command", "command": "echo shared"}
        hooks["hooks"]["PreToolUse"][1]["hooks"].append(shared)
        (self.project/".codex/hooks.json").write_text(json.dumps(hooks), encoding="utf-8")
        self.generate()
        expected = [other, {"matcher": "*", "hooks": [shared]}]
        self.assertEqual(json.loads(self.read(".codex/hooks.json"))["hooks"]["PreToolUse"][:-1], expected)
        self.generate("--bez-hlidace")
        self.generate()
        self.assertEqual(json.loads(self.read(".codex/hooks.json"))["hooks"]["PreToolUse"], expected)

    def test_invalid_hook_json_not_overwritten(self):
        self.project.mkdir()
        (self.project/".codex").mkdir()
        (self.project/".codex/hooks.json").write_text("{broken", encoding="utf-8")
        r = self.generate()
        self.assertIn("POZOR", r.stdout)
        self.assertEqual(self.read(".codex/hooks.json"), "{broken")
        self.assertFalse(json.loads(self.read(".rodokmen/instalace.json"))["network_hook"])

    def test_project_not_allowed_in_public_repo(self):
        gen = load("novy_projekt")
        with self.assertRaises(ValueError):
            gen.soukromy_cil(str(REPO/"rodinna-data"))

    def test_newer_revision_refused_before_changes(self):
        self.generate()
        (self.project/".skill_puvod.json").write_text(json.dumps({"id": "rodokmen-codex", "port_revision": 999}), encoding="utf-8")
        before = self.read("AGENTS.md")
        self.generate(good=False)
        self.assertEqual(before, self.read("AGENTS.md"))

    def test_foreign_project_refused(self):
        self.project.mkdir()
        (self.project/".skill_puvod.json").write_text('{"id":"other-fork"}', encoding="utf-8")
        self.generate(good=False)
        self.assertFalse((self.project/"data").exists())

    def test_outside_codex_directory_refused(self):
        self.project.mkdir()
        outside = self.root/"outside"
        outside.mkdir()
        link = self.project/".codex"
        try:
            os.symlink(outside, link, target_is_directory=True)
        except OSError:
            try:
                import _winapi
                _winapi.CreateJunction(str(outside), str(link))
            except (ImportError, OSError):
                self.skipTest("Nelze vytvořit symlink ani junction")
        try:
            self.generate(good=False)
            self.assertEqual(list(outside.iterdir()), [])
            self.assertFalse((self.project/"data").exists())
        finally:
            os.unlink(link) if os.path.islink(link) else os.rmdir(link)

    def test_version_checker_finds_registered_fork_offline(self):
        self.generate()
        r = subprocess.run(PY + [str(self.project/"tools/verze.py"), str(self.project), "--offline"], capture_output=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("→ AKTUALNI", r.stdout)
        self.assertIn("lucikus1979/rodokmen-codex", r.stdout)
        self.assertNotIn("claude plugin", r.stdout)

    def test_explicit_project_update(self):
        self.generate()
        (self.project/".skill_puvod.json").write_text('{"id":"rodokmen-codex","port_revision":0}', encoding="utf-8")
        r = subprocess.run(PY + [str(self.project/"tools/verze.py"), str(self.project), "--offline", "--aktualizovat-projekt"], capture_output=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(self.read(".skill_puvod.json"))["port_revision"], 2)

    def test_explicit_update_refuses_newer_project_revision(self):
        self.generate()
        old = '{"id":"rodokmen-codex","port_revision":999}'
        (self.project/".skill_puvod.json").write_text(old, encoding="utf-8")
        r = subprocess.run(PY + [str(self.project/"tools/verze.py"), str(self.project), "--offline", "--aktualizovat-projekt"], capture_output=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, 2)
        self.assertIn("PROJEKT_NOVEJSI", r.stdout)
        self.assertEqual(self.read(".skill_puvod.json"), old)

    def test_release_cache_is_scoped_to_url(self):
        verze = load("verze")
        from unittest.mock import patch
        import io, time
        cache = self.root/"versions.json"
        cache.write_text(json.dumps({"cas": time.time(), "url": "https://api.github.com/repos/upstream/releases/latest", "verze": "99.0.0"}), encoding="utf-8")
        with patch.object(verze.urllib.request, "urlopen", return_value=io.BytesIO(b'{"tag_name":"v0.13.0"}')) as request:
            self.assertEqual(verze.github("https://api.github.com/repos/our-fork/releases/latest", cache), "0.13.0")
            self.assertEqual(request.call_count, 1)
        with patch.object(verze.urllib.request, "urlopen", side_effect=AssertionError("cache nebyla použita")):
            self.assertEqual(verze.github("https://api.github.com/repos/our-fork/releases/latest", cache), "0.13.0")

    def test_native_hook_with_spaces_and_apostrophe(self):
        self.generate()
        hook = json.loads(self.read(".codex/hooks.json"))["hooks"]["PreToolUse"][0]["hooks"][0]
        payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "Invoke-WebRequest https://www.mza.cz/x"},
                              "cwd": str(self.project/"web"), "hook_event_name": "PreToolUse"}, ensure_ascii=False)
        cmd = hook["commandWindows"].split() if os.name == "nt" else ["sh", "-c", hook["command"]]
        r = subprocess.run(cmd, input=payload, capture_output=True, encoding="utf-8", cwd=self.root, env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")


class CodexGuard(unittest.TestCase):
    def guard(self, event):
        r = subprocess.run(PY+[str(SKILL/"tools/hlidac_site.py"), "--codex"],
                           input=json.dumps(event), capture_output=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout) if r.stdout.strip() else {}

    def call(self, tool, args):
        return self.guard({"tool_name": tool, "tool_input": args, "cwd": str(SKILL), "hook_event_name": "PreToolUse"})

    def test_canonical_bash_covers_powershell(self):
        for command in ("Invoke-WebRequest https://www.mza.cz/x", "curl.exe https://www.mza.cz/x",
                        "curl www.mza.cz/actapublica", "curl $archiv",
                        "1..5 | ForEach-Object { Invoke-RestMethod https://www.portafontium.eu/x }"):
            with self.subTest(command=command):
                self.assertEqual(self.call("Bash", {"command": command})["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_wrapped_and_local_work_allowed(self):
        self.assertEqual(self.call("Bash", {"command": "python -I -X utf8 tools/slusne.py curl https://www.portafontium.eu/x"}), {})
        self.assertEqual(self.call("Bash", {"command": "git status"}), {})
        self.assertEqual(self.call("Bash", {"command": "curl --version"}), {})
        self.assertEqual(self.call("apply_patch", {"command": "patch"}), {})

    def test_invalid_input_explicitly_denied(self):
        for event in ([], {}, {"tool_name": "Bash", "tool_input": {"cmd": 123}, "hook_event_name": "PreToolUse"}):
            with self.subTest(event=event):
                self.assertEqual(self.guard(event)["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_mcp_fetch_denied_browser_not_claimed_as_enforced(self):
        self.assertEqual(self.call("mcp__fetch__fetch", {"url": "https://www.mza.cz/x"})["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertEqual(self.call("mcp__browser__navigate", {"url": "https://www.mza.cz/x"}), {})


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    print(f"\n{result.testsRun-len(result.failures)-len(result.errors)-len(result.skipped)} z {result.testsRun} správně, přeskočeno {len(result.skipped)}")
    sys.exit(not result.wasSuccessful())
