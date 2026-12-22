# SPDX-License-Identifier: AGPL-3.0-only
"""Offline tests of scripts/android-version-code.py, of the number in client/version.env and of the
client-build.yml steps that give it to the APK and the Google Play bundle (scripts/ci.sh client):

    python3 -I -B -m unittest discover -s scripts -p 'test_android_version_code.py'
"""
import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(HERE, "android-version-code.py")
WORKFLOW = os.path.join(ROOT, ".github", "workflows", "client-build.yml")

_spec = importlib.util.spec_from_file_location("android_version_code", SCRIPT)
avc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(avc)


def version_env(version, code=None):
    """client/version.env of <version>; without a number as up to 1.9.4."""
    return f"# a comment\nHJV_VERSION={version}\n" + (f"HJV_ANDROID_VERSION_CODE={code}\n" if code else "")


class Repo:
    """A throwaway repository with a copy of the script; each release is a commit with its tag."""

    def __init__(self, case):
        self.root = tempfile.mkdtemp()
        case.addCleanup(shutil.rmtree, self.root)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GITHUB_"))}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_NAME="tester",
                        GIT_AUTHOR_EMAIL="tester@example.org", GIT_COMMITTER_NAME="tester",
                        GIT_COMMITTER_EMAIL="tester@example.org")
        for name in ("scripts", "client"):
            os.mkdir(os.path.join(self.root, name))
        shutil.copy(SCRIPT, os.path.join(self.root, "scripts"))
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, env=self.env, check=True, capture_output=True)

    def put(self, text):
        with open(os.path.join(self.root, "client", "version.env"), "w", encoding="utf-8", newline="") as f:
            f.write(text)

    def release(self, version, code=None, tag=None):
        self.put(version_env(version, code))
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", version)
        self.git("tag", "-a", tag or f"client-{version}", "-m", f"HJViewer {version}")

    def run(self, *args, **env):
        """(exit code, output) of the script in this repository."""
        done = subprocess.run(["python3", "-I", "-B", "scripts/android-version-code.py", *args], cwd=self.root,
                              env={**self.env, **env}, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr

    def since(self, version, code):
        """--since-release with <version> and <code> in client/version.env."""
        self.put(version_env(version, code))
        return self.run("--since-release")


class NumberTest(unittest.TestCase):
    BAD = {
        "none": "HJV_VERSION=1.9.5\n",
        "in a comment": version_env("1.9.5") + "# HJV_ANDROID_VERSION_CODE=263162030\n",
        "two": version_env("1.9.5", 263162030) + "HJV_ANDROID_VERSION_CODE=263162031\n",
        "empty": version_env("1.9.5") + "HJV_ANDROID_VERSION_CODE=\n",
        "a version": version_env("1.9.5", "1.9.5"),
        "letters": version_env("1.9.5", "26316203O"),
        "a sign": version_env("1.9.5", "+263162030"),
        "a leading zero": version_env("1.9.5", "0263162030"),
        "quotes": version_env("1.9.5", '"263162030"'),
        "a space before": version_env("1.9.5", " 263162030"),
        "a space after": version_env("1.9.5", "263162030 "),
        "a comment after": version_env("1.9.5", "263162030 # the next"),
        "an export": version_env("1.9.5") + "export HJV_ANDROID_VERSION_CODE=263162030\n",
        "CRLF": version_env("1.9.5", 263162030).replace("\n", "\r\n"),
        "a digit too many": version_env("1.9.5", 2631620300),
        "above Google Play's limit": version_env("1.9.5", 2100000001),
        "no room for Flutter's 2000": version_env("1.9.5", 2000),
        "a long number": version_env("1.9.5", "9" * 5000),
    }

    def test_the_number_of_this_tree_is_above_those_of_the_clock(self):
        with open(os.path.join(ROOT, "client", "version.env"), encoding="utf-8", newline="") as f:
            self.assertGreater(avc.number(f.read(), "client/version.env"), avc.CLOCK)

    def test_a_missing_odd_or_too_large_number_is_refused(self):
        for text in (version_env("1.9.5", 263162030), "HJV_ANDROID_VERSION_CODE=263162030"):
            self.assertEqual(avc.number(text, "the file"), 263162030)
        for code in (2001, 2100000000):
            self.assertEqual(avc.number(version_env("1.9.5", code), "the file"), code)
        for name, text in self.BAD.items():
            with self.subTest(name), self.assertRaisesRegex(avc.Problem, "the file.*HJV_ANDROID_VERSION_CODE"):
                avc.number(text, "the file")

    def test_the_later_steps_get_the_number_or_nothing(self):
        repo = Repo(self)
        given = os.path.join(repo.root, "github-env")
        repo.put(version_env("1.9.5", 263162030))
        code, out = repo.run("--pin", GITHUB_ENV=given, GITHUB_ACTIONS="true")
        self.assertEqual(code, 0, out)
        with open(given) as f:
            self.assertEqual(f.read(), "HJV_ANDROID_VERSION_CODE=263162030\nAPK_BUILD_NUMBER=263160030\n")
        os.remove(given)
        self.assertEqual(repo.run(GITHUB_ENV=given)[0], 0)  # the check alone hands on nothing
        for name in ("none", "letters", "a digit too many"):
            repo.put(self.BAD[name])
            for args in ((), ("--pin",)):
                code, out = repo.run(*args, GITHUB_ENV=given, GITHUB_ACTIONS="true")
                self.assertEqual(code, 1, out)
                self.assertRegex(out, r"^::error::client/version\.env.*HJV_ANDROID_VERSION_CODE")
        os.remove(os.path.join(repo.root, "client", "version.env"))
        self.assertEqual(repo.run("--pin", GITHUB_ENV=given)[0], 1)
        self.assertFalse(os.path.exists(given))


class SinceReleaseTest(unittest.TestCase):
    def test_a_raised_version_needs_a_raised_number(self):
        repo = Repo(self)
        repo.release("1.9.4")
        repo.release("1.9.5", 263162030)
        for number in (263162030, 263162029):
            code, out = repo.since("1.9.6", number)
            self.assertEqual(code, 1, out)
            self.assertIn("client-1.9.5's", out)
            self.assertIn("(263162031, or more", out)
            self.assertNotIn(repo.root, out)
        self.assertEqual(repo.since("1.9.6", 263162031)[0], 0)
        # numbers may be left out: Google Play had a higher one
        self.assertEqual(repo.since("1.9.6", 263162035)[0], 0)

    def test_a_tagged_version_keeps_its_number(self):
        repo = Repo(self)
        repo.release("1.9.4")
        # until its tag is there a version may still take another number, and its tag changes nothing
        # in what the check says: scripts/ci.sh has that in the key of the passes it reuses
        self.assertEqual(repo.since("1.9.5", 263162031)[0], 0)
        before = repo.since("1.9.5", 263162030)
        repo.release("1.9.5", 263162030)
        self.assertEqual(repo.since("1.9.5", 263162030), before)
        self.assertEqual(before[0], 0, before[1])
        self.assertNotIn("skipped", before[1])
        # a build with a change gets 1.9.6 with 263162031: under 1.9.5 the number would be used twice
        for number in (263162031, 263162029):
            code, out = repo.since("1.9.5", number)
            self.assertEqual(code, 1, out)
            self.assertRegex(out, rf"{number} is not 263162030, client-1\.9\.5's: .*raise HJV_VERSION and")
        self.assertEqual(repo.since("1.9.6", 263162031)[0], 0)

    def test_a_tag_of_the_clock_holds_no_number(self):
        # main between 1.9.4 and 1.9.5: the version is 1.9.4's still, and the file has the next number
        repo = Repo(self)
        repo.release("1.9.3")
        repo.release("1.9.4")
        for number, status in ((263162029, 1), (263162030, 0)):
            code, out = repo.since("1.9.4", number)
            self.assertEqual(code, status, out)
            self.assertIn("263162029, 1.9.4's", out)

    def test_the_release_is_the_newest_below_by_number(self):
        repo = Repo(self)
        repo.release("1.9.9", 263162040)
        repo.release("1.9.10", 263162041)
        repo.release("1.9.2")
        for tag in ("client-2.0.0", "client-1.9.10-rc1", "client-1.9", "server-2026.11.11"):
            repo.release("1.9.10", 263162999, tag=tag)
        code, out = repo.since("1.9.11", 263162041)
        self.assertEqual(code, 1, out)
        self.assertIn("client-1.9.10's", out)
        self.assertEqual(repo.since("1.9.11", 263162042)[0], 0)
        self.assertEqual(repo.since("1.9.10", 263162041)[0], 0)

    def test_releases_of_the_clock_had_1_9_4s_at_most(self):
        repo = Repo(self)
        repo.release("1.9.4")
        for number, status in ((263162029, 1), (263162030, 0)):
            code, out = repo.since("1.9.5", number)
            self.assertEqual(code, status, out)
            self.assertIn("263162029, 1.9.4's", out)

    def test_a_slip_of_the_keyboard_is_no_next_number(self):
        repo = Repo(self)
        repo.release("1.9.5", 263162030)
        code, out = repo.since("1.9.6", 263612031)
        self.assertEqual(code, 1, out)
        self.assertIn("never goes down again", out)

    def test_a_clone_without_tags_says_that_it_skipped(self):
        repo = Repo(self)
        for number, status in ((263162029, 1), (263162030, 0)):
            code, out = repo.since("1.9.6", number)
            self.assertEqual(code, status, out)
            # scripts/ci.sh counts such a line (count_skips), and a strict run fails on it
            self.assertRegex(out, r"^skipped: .*git fetch --tags")

    def test_a_release_whose_file_is_odd_is_refused(self):
        repo = Repo(self)
        repo.release("1.9.5", "263162030 ")
        code, out = repo.since("1.9.6", 263162031)
        self.assertEqual(code, 1, out)
        self.assertIn("client-1.9.5:client/version.env", out)


class WorkflowTest(unittest.TestCase):
    """client-build.yml: the APK and the bundle carry the number, and the clock is the iOS job's."""

    @classmethod
    def setUpClass(cls):
        try:
            import yaml
        except ImportError:
            raise unittest.SkipTest("PyYAML is not installed")
        with open(WORKFLOW, encoding="utf-8") as f:
            cls.jobs = yaml.safe_load(f)["jobs"]

    def names(self, job):
        return [s.get("name") for s in self.jobs[job]["steps"]]

    def step(self, job, name):
        return self.jobs[job]["steps"][self.names(job).index(name)]

    def test_the_checks_job_reads_the_number_before_anything_is_built(self):
        self.assertEqual(self.step("preflight", "Check the Android version code"), {
            "name": "Check the Android version code",
            "if": "steps.plan.outputs.android == 'true'",
            "run": "python3 -I scripts/android-version-code.py",
        })
        names = self.names("preflight")
        self.assertGreater(names.index("Check the Android version code"), names.index("Check out hjviewer"))

    def test_the_android_job_reads_it_from_the_source_commit(self):
        # right after the checkout of the source commit, whatever kind of run it is
        at = self.names("android").index("Android version code")
        self.assertEqual(self.jobs["android"]["steps"][at], {
            "name": "Android version code",
            "shell": "bash",
            "working-directory": "${{ github.workspace }}",
            "run": "python3 -I scripts/android-version-code.py --pin",
        })
        checkout = self.jobs["android"]["steps"][at - 1]
        self.assertEqual((checkout["name"], checkout["with"]["ref"]),
                         ("Check out hjviewer", "${{ needs.preflight.outputs.source_sha }}"))

    def test_the_apk_and_the_bundle_get_the_same_number(self):
        given = {"HJV_ANDROID_VERSION_CODE": 263162030, "APK_BUILD_NUMBER": 263162030 - avc.ARM64}
        builds = re.findall(r'flutter build (apk|appbundle) (.*) --build-number "\$([A-Z_]+)"$',
                            "\n".join(s.get("run", "") for s in self.jobs["android"]["steps"]), re.M)
        self.assertEqual([kind for kind, _, _ in builds], ["apk", "appbundle"])
        for kind, options, variable in builds:
            # an arm64 APK of --split-per-abi gets Flutter's 2000 on top, a bundle does not
            self.assertEqual("--split-per-abi" in options, kind == "apk")
            self.assertEqual(given[variable] + (avc.ARM64 if kind == "apk" else 0), 263162030, kind)
        # and both are read back: the APK in every build (test_release_info.py), the bundle where one is made
        self.assertNotIn("if", self.step("android", "Write release.json and SHA256SUMS"))
        self.assertIn('--build "${HJV_ANDROID_VERSION_CODE:?}"', self.step("android", "Write release.json and SHA256SUMS")["run"])
        self.assertIn('[ "$vc" = "$HJV_ANDROID_VERSION_CODE" ] || fail', self.step("android", "Sign and check Play bundle")["run"])

    def test_only_the_ios_build_number_is_the_time(self):
        # tools/hjv-release works out TestFlight's 90 days from it (src/time.rs)
        self.assertEqual(self.step("ios", "Build number")["run"], 'echo "BUILD_NUMBER=$(date -u +%y%j%H%M)" >> "$GITHUB_ENV"')
        for step in self.jobs["android"]["steps"]:
            self.assertNotRegex(step.get("run", ""), r"\bdate -u|\$\{?BUILD_NUMBER", step.get("name"))


if __name__ == "__main__":
    unittest.main()
