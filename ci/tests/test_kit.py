"""The spec checker's own tests: python -m unittest discover ci/tests"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import american_english  # noqa: E402
import spec_coverage  # noqa: E402

PANDAS = """# Pandas and dens (PANDA, ST-HUD)
- **PANDA-001** Tested by the build.
- **PANDA-002** Checked with the game running.
- **PANDA-003** Looked at by hand. [manual]
- **PANDA-004** Not built yet. [todo]
- **PANDA-005** Forgotten.
- **ST-HUD-002** A prefix in two parts.
- ~~**PANDA-006**~~ Retired, replaced by PANDA-005.
"""


class Coverage(unittest.TestCase):
    def report(self, specs=PANDAS, tests="", game=""):
        old, tmp = os.getcwd(), tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, old)
        os.chdir(tmp.name)
        for path, text in {"docs/specs/README.md": "pandas.md", "docs/specs/pandas.md": specs,
                           "Tests/A.cs": tests, "scripts/PandaSmoke.cs": game, "scripts/Other.cs": "PANDA-005"}.items():
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        return spec_coverage.analyze("docs/specs", ["Tests"], ["scripts/*Smoke*.cs"], root=".")

    def test_every_status(self):   # KIT-001, KIT-005
        r = self.report(tests="void PANDA_001_Works() ST_HUD_002", game='"PANDA-002: drawn" PANDA-001')
        self.assertEqual({q.id: q.status for q in r.areas[0].active()},
                         {"PANDA-001": "covered", "PANDA-002": "in game", "PANDA-003": "manual",
                          "PANDA-004": "todo", "PANDA-005": "untested", "ST-HUD-002": "covered"})
        self.assertEqual(r.problems, [])

    def test_bad_citations_are_problems(self):   # KIT-002
        r = self.report(tests="PANDA-099\nPANDA-006\nPNADA-001\nSHA-256")
        self.assertEqual(len(r.problems), 3, r.problems)

    def test_bad_specs_are_problems(self):   # KIT-003, KIT-004
        r = self.report(specs="# Pandas (PANDA)\n- **PANDA-1** Short.\n- **GOOSE-001** Elsewhere.\n"
                              "- **PANDA-002** One.\n- **PANDA-002** Two.\n- **PANDA-003** The colour.\n")
        self.assertEqual(len(r.problems), 4, r.problems)

    def test_quoted_british_words_are_fine(self):   # KIT-004
        self.assertEqual([u for _, _, u in american_english.find("cancelled")], ["canceled"])
        self.assertEqual(self.report(specs="# Pandas (PANDA)\n- **PANDA-001** Says `cancelled`. [manual]\n").problems, [])


if __name__ == "__main__":
    unittest.main()
