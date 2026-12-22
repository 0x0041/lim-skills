#!/usr/bin/env python3
"""Self-check of the release tools in both directions: a clean tree passes, a planted one fails.

Run: python3 scripts/tests/test_gates.py      (standard library only, no network)

Every planted sample is invented and assembled from pieces, so that this file itself passes the
gates. gitleaks, the lim-outbound detector and curl are replaced with small stand-ins; when a
real gitleaks is on PATH, one more test runs it too.
"""
import json
import os
import random
import shutil
import string
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
EXAMPLE_TERMS = os.path.join(os.path.dirname(SCRIPTS), "examples", "personal-terms.example.txt")

SECRET = "gh" + "p_" + "".join(random.Random(7).choices(string.ascii_letters + string.digits, k=36))
HOME_PATH = "/Us" + "ers/tobbit/notes"
TERM = "Quenne" + "wick"
MAIL = "tobbit" + "@" + "vellmoor" + ".net"
CARD = "t" + "_" + "9f8e7d6c"
FOREIGN = "\u03c4" + "\u03bf" + "\u03bd" + "\u03bf"  # four Greek letters, some of them look like Latin ones

FAKE_GITLEAKS = """#!{python}
import json, os, sys
root, report = sys.argv[2], sys.argv[sys.argv.index("--report-path") + 1]
found = []
for folder, _, names in os.walk(root):
    for name in names:
        path = os.path.join(folder, name)
        if "gh" + "p_" in open(path, encoding="utf-8", errors="replace").read():
            found.append({{"RuleID": "fake-token", "File": path}})
json.dump(found, open(report, "w"))
sys.exit(1 if found else 0)
"""

FAKE_DETECTOR = """import re
class Finding:
    type = "fake-token"
def find_secrets(text):
    return [Finding() for _ in re.finditer("gh" + "p_", text)]
"""

FAKE_CURL = """#!{python}
import os, sys
url = sys.argv[-1]
if "raw.githubusercontent.com" in url:
    source = os.path.join({served!r}, url.split("/main/", 1)[1])
    known = os.path.exists(source)
    with open(sys.argv[sys.argv.index("-o") + 1], "wb") as out:
        out.write(open(source, "rb").read() if known else b"not found")
    print("200" if known else "404", end="")
elif "/commits" in url:
    print('"email": "' + {mail!r} + '"')
else:
    print('"private": false,')
"""


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="gates-test-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.tree = os.path.join(self.tmp, "tree")
        self.put("README.md", "# A tool\n\nInstall it into ~/.hermes and write to hello@example.com.\n")
        self.put("LICENSE", "MIT License\n")
        self.terms = self.write("terms.txt", "# invented\n" + TERM + "\nword:tob\n")
        self.gitleaks = self.write("gitleaks", FAKE_GITLEAKS.format(python=sys.executable), 0o755)
        self.write("detector/limoutbound/__init__.py", "")
        self.write("detector/limoutbound/secrets.py", FAKE_DETECTOR)
        self.detector = os.path.join(self.tmp, "detector")

    def write(self, name, text, mode=0o644):
        path = os.path.join(self.tmp, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.chmod(path, mode)
        return path

    def put(self, name, text):
        return self.write(os.path.join("tree", name), text)

    def run_tool(self, command, env=None):
        clean = {k: v for k, v in os.environ.items()
                 if k not in ("RELEASE_TERMS_FILE", "GITLEAKS", "LIM_OUTBOUND_DIR", "RELEASE_GATES_TMP")}
        clean.update(HERMES_HOME=os.path.join(self.tmp, "no-home"), PYTHONDONTWRITEBYTECODE="1", **(env or {}))
        proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=clean)
        return proc.returncode, proc.stdout.decode("utf-8")

    def python(self, script, *args):
        return self.run_tool([sys.executable, os.path.join(SCRIPTS, script)] + list(args))

    def gates(self, *extra, terms=True, detector=True):
        args = [self.tree, "--gitleaks", self.gitleaks, "--tmp", self.tmp]
        args += ["--terms", self.terms] if terms else []
        args += ["--detector", self.detector] if detector else []
        return self.python("release_gates.py", *(args + list(extra)))

    def trace(self, *extra):
        return self.python("trace_gate.py", "--terms", self.terms, *(list(extra) + [self.tree]))

    def failed(self, output):
        return [line.split()[0].strip("[]") for line in output.splitlines() if "] FAIL" in line]


class ReleaseGates(Case):
    def test_clean_tree_passes(self):
        code, out = self.gates()
        self.assertEqual((code, self.failed(out)), (0, []), out)
        self.assertIn("RESULT: PASS", out)

    def test_each_planted_sample_fails_its_own_gate(self):
        samples = {"secret": (SECRET, ["A1", "A2"]), "term": ("by " + TERM.upper(), ["A3"]),
                   "word": ("Tob wrote it", ["A3"]), "path": (HOME_PATH, ["B"]),
                   "disk": ("/Vol" + "umes/Lanternfish/copy", ["B"]),
                   "tilde": ("~" + "/Documents", ["B"]), "letters": (FOREIGN, ["C"])}
        for name, (text, expected) in samples.items():
            with self.subTest(name):
                planted = self.put("docs/note.md", "intro\n" + text + "\n")
                code, out = self.gates()
                self.assertEqual((code, self.failed(out)), (1, expected), out)
                self.assertNotIn(text, out, "the report must not repeat what it found")
                os.remove(planted)

    def test_everything_planted_at_once(self):
        self.put("src/.env", SECRET + "\n" + HOME_PATH + "\n" + TERM + "\n" + FOREIGN + "\n")
        code, out = self.gates()
        self.assertEqual((code, self.failed(out)), (1, ["A1", "A2", "A3", "B", "C", "D"]), out)

    def test_word_entry_does_not_match_inside_a_word(self):
        self.put("a.md", "The October release.\n")
        self.assertEqual(self.gates()[0], 0)

    def test_system_mount_points_are_not_personal(self):
        self.put("a.md", "/System/Vol" + "umes/Data\n")
        self.assertEqual(self.gates()[0], 0)

    def test_a_term_in_a_file_name_is_found(self):
        self.put(TERM + ".md", "text\n")
        self.assertEqual(self.failed(self.gates()[1]), ["A3"])

    def test_missing_detector_fails_aloud_and_can_be_skipped(self):
        code, out = self.gates(detector=False)
        self.assertEqual((code, self.failed(out)), (1, ["A2"]), out)
        self.assertIn("not installed", out)
        code, out = self.gates("--skip", "A2", detector=False)
        self.assertEqual(code, 0, out)
        self.assertIn("RESULT: PASS (skipped: A2)", out)

    def test_missing_gitleaks_fails(self):
        code, out = self.gates("--gitleaks", os.path.join(self.tmp, "absent"))
        self.assertEqual((code, self.failed(out)), (1, ["A1"]), out)

    def test_unusable_term_list_fails(self):
        self.assertEqual(self.failed(self.gates(terms=False)[1]), ["A3"])
        empty = self.write("empty.txt", "# nothing\n")
        self.assertEqual(self.failed(self.gates("--terms", empty)[1]), ["A3"])
        inside = self.put("terms.txt", "zzz\n")
        self.assertIn("inside the tree", self.gates("--terms", inside)[1])

    def test_letters_option(self):
        self.put("a.md", "caf\u00e9, 5 \u00b5s\n")
        self.assertEqual(self.gates()[0], 0)
        self.assertEqual(self.failed(self.gates("--letters", "ascii")[1]), ["C"])
        self.put("a.md", FOREIGN + "\n")
        self.assertEqual(self.gates("--letters", "off")[0], 0)
        self.assertEqual(self.gates("--letters-exempt", "a.md")[0], 0)

    def test_empty_and_absent_trees_do_not_pass(self):
        empty = os.path.join(self.tmp, "empty")
        os.mkdir(empty)
        for script in ("release_gates.py", "trace_gate.py"):
            self.assertEqual(self.python(script, "--terms", self.terms, empty)[0], 1)
            self.assertEqual(self.python(script, "--terms", self.terms, empty + "-absent")[0], 2)

    def test_example_term_list_loads(self):
        self.assertEqual(self.gates("--terms", EXAMPLE_TERMS)[0], 0)
        self.put("a.md", "Project Lantern" + "fish\n")
        self.assertEqual(self.failed(self.gates("--terms", EXAMPLE_TERMS)[1]), ["A3"])

    @unittest.skipUnless(shutil.which("gitleaks"), "gitleaks is not installed")
    def test_with_the_real_gitleaks(self):
        real = ("--gitleaks", shutil.which("gitleaks"), "--skip", "A2")
        self.assertEqual(self.gates(*real)[0], 0)
        self.put("config.txt", "token = " + SECRET + "\n")
        code, out = self.gates(*real)
        self.assertEqual((code, self.failed(out)), (1, ["A1"]), out)
        self.assertNotIn(SECRET, out)


class TraceGate(Case):
    def test_clean_tree_passes(self):
        code, out = self.trace()
        self.assertEqual(code, 0, out)

    def test_each_trace_fails_with_its_line(self):
        samples = {"email": MAIL, "board-card-id": "see " + CARD, "private-term": TERM.lower(),
                   "public-ipv4": "at 93.184." + "216.34", "phone": "+1 555 " + "010 0199"}
        for rule, text in samples.items():
            with self.subTest(rule):
                self.put("a.md", "intro\n" + text + "\n")
                code, out = self.trace()
                self.assertEqual(code, 1, out)
                self.assertIn("a.md:2 " + rule, out)
                self.assertNotIn(text, out)

    def test_dates_are_listed_not_failed(self):
        self.put("a.md", "since 2020-" + "01-02\n")
        code, out = self.trace("-v")
        self.assertEqual(code, 0, out)
        self.assertIn("to read: a.md:1 dated-case", out)

    def test_word_list_is_required_unless_waived(self):
        self.assertEqual(self.python("trace_gate.py", self.tree)[0], 1)
        self.assertEqual(self.python("trace_gate.py", "--no-terms", self.tree)[0], 0)

    def test_own_rule_and_allowed_value(self):
        self.put("a.md", "OPS-12 and " + CARD + "\n")
        self.assertEqual(self.trace("--allow", CARD)[0], 0)
        self.assertEqual(self.trace("--allow", CARD, "--rule", r"ticket=\bOPS-\d+\b")[0], 1)


class Upload(Case):
    def manifest(self):
        path = os.path.join(self.tmp, "sha", "demo.txt")
        code, out = self.python("blob_manifest.py", "manifest", self.tree, "--out", path)
        self.assertEqual(code, 0, out)
        return path, [dict(zip(("sha", "path"), line.split("  ", 1))) for line in out.splitlines()]

    def diff(self, manifest, remote):
        return self.python("blob_manifest.py", "diff", manifest, self.write("remote.json", json.dumps(remote)))

    def test_hash_is_the_git_blob_hash(self):
        self.put("empty", "")
        _, entries = self.manifest()
        self.assertIn({"sha": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391", "path": "empty"}, entries)

    def test_diff_both_ways(self):
        path, entries = self.manifest()
        self.assertEqual(self.diff(path, entries)[0], 0)
        self.assertEqual(self.diff(path, {"tree": entries, "truncated": True})[0], 1)
        self.assertIn("MISSING", self.diff(path, entries[1:])[1])
        self.assertIn("EXTRA", self.diff(path, entries + [{"path": "x", "sha": "0" * 40}])[1])
        self.assertIn("MISMATCH", self.diff(path, [dict(e, sha="0" * 40) for e in entries])[1])

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_public_check_with_a_stand_in_for_curl(self):
        self.put("docs/two words.md", "text\n")
        path, _ = self.manifest()
        served = os.path.join(self.tmp, "served")
        shutil.copytree(self.tree, served)
        os.rename(os.path.join(served, "docs", "two words.md"), os.path.join(served, "docs", "two%20words.md"))
        noreply = "1+someone" + "@" + "users.noreply.github.com"

        def check(mail):
            self.write("bin/curl", FAKE_CURL.format(python=sys.executable, served=served, mail=mail), 0o755)
            env = {"PATH": os.path.join(self.tmp, "bin") + os.pathsep + os.environ["PATH"],
                   "MANIFEST_DIR": os.path.dirname(path), "OUT": os.path.join(self.tmp, "out")}
            return self.run_tool(["sh", os.path.join(SCRIPTS, "verify_public_repo.sh"), "someone", "demo"], env)

        code, out = check(noreply)
        self.assertEqual(code, 0, out)
        self.assertIn("files 3/3", out)
        code, out = check(MAIL)
        self.assertEqual(code, 1, out)
        self.assertNotIn(MAIL, out)
        with open(os.path.join(served, "LICENSE"), "a", encoding="utf-8") as fh:
            fh.write(" ")
        code, out = check(noreply)
        self.assertEqual(code, 1, out)
        self.assertIn("LICENSE", out)


if __name__ == "__main__":
    unittest.main()
