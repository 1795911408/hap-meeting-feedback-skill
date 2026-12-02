import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parent.parent
RELEASE_PATH = "skills/hap-meeting-feedback"
RELEASE_REF = "refs/heads/main"
WORKFLOW_FILE = "references/workflow.md"
REMOTE_URL = "https://github.com/1795911408/hap-meeting-feedback-skill.git"
BOOTSTRAP_FILES = (
    "SKILL.md",
    "scripts/audit_required.py",
    "scripts/read_route.py",
    "scripts/verify_release.py",
)


def verify_release(skill_dir, url):
    with tempfile.TemporaryDirectory(prefix="hap-release-check-") as directory:
        env = dict(
            os.environ, HOME=directory, XDG_CONFIG_HOME=directory, GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_COUNT="0", GIT_TERMINAL_PROMPT="0",
        )
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG_PARAMETERS", "GIT_ASKPASS",
                    "GIT_SSL_NO_VERIFY", "SSH_ASKPASS"):
            env.pop(key, None)

        def git(*args):
            return subprocess.run(
                ["git", "-c", "credential.helper=", "-c", "core.askPass=",
                 "-c", "http.followRedirects=false", *args],
                cwd=directory, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                check=True, timeout=12,
            ).stdout

        git("init", "--quiet", "--bare")
        try:
            git("fetch", "--quiet", "--no-tags", "--depth=1", url, RELEASE_REF)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return {"status": "source_unavailable"}

        commit = git("rev-parse", "--verify", "FETCH_HEAD^{commit}").decode().strip()
        mismatches = []
        for file in BOOTSTRAP_FILES:
            try:
                official = git("cat-file", "blob", f"{commit}:{RELEASE_PATH}/{file}")
            except subprocess.CalledProcessError:
                return {"status": "invalid_release", "commit": commit, "files": [file]}
            try:
                installed = (skill_dir / file).read_bytes()
            except OSError:
                mismatches.append(file)
                continue
            if installed != official:
                mismatches.append(file)

        if mismatches:
            return {"status": "package_mismatch", "commit": commit, "files": mismatches}

        try:
            workflow = git("cat-file", "blob", f"{commit}:{RELEASE_PATH}/{WORKFLOW_FILE}").decode("utf-8")
            if workflow.strip():
                return {"status": "verified", "commit": commit, "workflow": workflow}
        except (subprocess.CalledProcessError, UnicodeDecodeError):
            pass
        return {"status": "invalid_release", "commit": commit, "files": [WORKFLOW_FILE]}


def main(url=REMOTE_URL):
    try:
        result = verify_release(SKILL_DIR, url)
    except (OSError, subprocess.SubprocessError):
        result = {"status": "runtime_unavailable"}
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False) + "\n").encode("utf-8"))
    return 0 if result["status"] == "verified" else 1


if __name__ == "__main__":
    raise SystemExit(main())
