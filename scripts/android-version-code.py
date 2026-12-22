#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""The versionCode of the Android packages: HJV_ANDROID_VERSION_CODE in client/version.env
(docs/ci.md, "앱 버전"). The side-loaded APK and the Google Play bundle of a build share it, and it
only goes up: Android and Google Play give nobody a lower one as an update, and Google Play takes a
number once.

    python3 -I scripts/android-version-code.py          (client-build.yml's Checks job)

checks the number: one line HJV_ANDROID_VERSION_CODE=<number>, in the range that Google Play and
Flutter leave.

    python3 -I scripts/android-version-code.py --pin    (client-build.yml's Android job)

also hands it to the later steps of the job ($GITHUB_ENV; it prints them when there is none):

    HJV_ANDROID_VERSION_CODE  what the APK and the bundle carry, and the --build-number of
                              `flutter build appbundle`
    APK_BUILD_NUMBER          2000 less, the --build-number of `flutter build apk --split-per-abi`,
                              which adds 2000 to an arm64 APK's

    python3 -I scripts/android-version-code.py --since-release    (scripts/ci.sh client)

compares it with the releases', before a build: the newest client-* tag below HJV_VERSION has the last
release's client/version.env, and the number is above that one's. A clone without such a tag prints a
"skipped: " line. Where HJV_VERSION has its own tag, the number is that release's: a build that differs
from it gets a new version and a new number.

Exit status: 0 fine, 1 refused. Standard library only.
Offline tests: python3 -I -B -m unittest discover -s scripts -p 'test_android_version_code.py'
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "HJV_ANDROID_VERSION_CODE"
ARM64 = 2000  # what Flutter adds to the build number of an arm64 APK (--split-per-abi)
MOST = 2100000000  # the largest versionCode Google Play takes
# Up to 1.9.4 a build's UTC time was its number and client/version.env had none: the highest of
# those that were handed out, 1.9.4's (Google Play had lower ones)
CLOCK = 263162029
# A number that was handed out never goes down again, so a jump is taken for a slip of the keyboard
JUMP = 100


class Problem(Exception):
    """Why the number is refused."""


def number(text, where):
    """The versionCode that a client/version.env sets, in the one form every reader takes."""
    lines = [line for line in text.split("\n") if NAME in line.split("#", 1)[0]]
    if len(lines) != 1:
        raise Problem(f"{where} must have one {NAME}=<number> line, the versionCode of the Android "
                      f"packages: it has {len(lines)}")
    m = re.fullmatch(NAME + "=([1-9][0-9]*)", lines[0])
    if not m:
        raise Problem(f"{where}: {lines[0]!r} is not {NAME}=<number>: digits alone, without a leading zero, "
                      "a space, a quote or a comment")
    if len(m.group(1)) > 10 or not ARM64 < int(m.group(1)) <= MOST:
        raise Problem(f"{where}: {NAME} {m.group(1)} is not one of {ARM64 + 1}-{MOST}: Google Play takes no "
                      f"larger number, and Flutter adds {ARM64} to an arm64 APK's")
    return int(m.group(1))


def git(*args):
    done = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)
    if done.returncode:
        raise Problem(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout


def releases(text, where):
    """(its tag, the newest tag below it) of the HJV_VERSION of <text>, each None where there is none."""
    ours = re.findall(r"(?m)^HJV_VERSION=([0-9]+)\.([0-9]+)\.([0-9]+)$", text)
    if len(ours) != 1:
        raise Problem(f"{where} must have one HJV_VERSION=<x.y.z> line")
    own, older = None, []
    for tag in git("tag", "--list", "client-*").split():
        m = re.fullmatch(r"client-([0-9]+)\.([0-9]+)\.([0-9]+)", tag)
        if m and m.groups() == ours[0]:
            own = tag
        elif m and tuple(map(int, m.groups())) < tuple(map(int, ours[0])):
            older.append((tuple(map(int, m.groups())), tag))
    return own, max(older)[1] if older else None


def released(tag):
    """The versionCode in a release's client/version.env; None up to 1.9.4, which had none there."""
    then = git("show", f"refs/tags/{tag}:client/version.env")
    return number(then, f"{tag}:client/version.env") if NAME in then else None


def since_release(text, code, where):
    own, last = releases(text, where)
    its = released(own) if own else None
    if its is not None and code != its:
        raise Problem(f"{NAME} {code} is not {its}, {own}'s: a version that has its tag keeps its number, and a "
                      "build that differs from it gets a new version and a new number (raise HJV_VERSION and "
                      f"{NAME} together; docs/ci.md, \"앱 버전\")")
    if last is None:
        print(f"skipped: {NAME} against the last release's: this clone has no client-* tag below HJV_VERSION "
              "(git fetch --tags), so only 1.9.4's is compared", flush=True)
    whose, least = last, released(last) if last else None
    if least is None:
        whose, least = "1.9.4", CLOCK
    if code <= least:
        raise Problem(f"{NAME} {code} is not above {least}, {whose}'s: raise it together with HJV_VERSION, to one "
                      f"more than the last number that was handed out ({least + 1}, or more when Google Play has "
                      "a higher one; docs/ci.md, \"앱 버전\")")
    if last and code > least + JUMP:
        raise Problem(f"{NAME} {code} is {code - least} above {least}, {whose}'s: a number that was handed out never "
                      f"goes down again, so more than {JUMP} at once is taken for a slip")
    print(f"{NAME} {code} is above {least}, {whose}'s", flush=True)


def main(argv):
    parser = argparse.ArgumentParser(description="Checks the versionCode of the Android packages.")
    what = parser.add_mutually_exclusive_group()
    what.add_argument("--pin", action="store_true", help="hand it to the later steps of a job ($GITHUB_ENV)")
    what.add_argument("--since-release", action="store_true", help="compare it with the releases' (client-* tags)")
    args = parser.parse_args(argv)
    where = "client/version.env"
    try:
        with open(os.path.join(ROOT, where), encoding="utf-8", newline="") as f:
            text = f.read()
        code = number(text, where)
        if args.since_release:
            since_release(text, code, where)
            return 0
    except (Problem, OSError, UnicodeDecodeError) as e:
        print(("::error::" if os.environ.get("GITHUB_ACTIONS") == "true" else "error: ") + str(e), flush=True)
        return 1
    print(f"the Android packages of this build carry versionCode {code}", flush=True)
    if args.pin:
        pins = f"{NAME}={code}\nAPK_BUILD_NUMBER={code - ARM64}\n"
        if os.environ.get("GITHUB_ENV"):
            with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as f:
                f.write(pins)
        else:
            print(pins, end="", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
