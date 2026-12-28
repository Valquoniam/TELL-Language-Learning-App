"""`make deploy`: put the secrets from tell-backend/.env in Google Cloud Secret Manager, then deploy to Cloud Run.

- Secrets (database URL, session secret, encryption key, API keys) go to Secret Manager, one secret each
  (tell-database-url…). A new version is added only when the value in .env changed; older versions are disabled,
  not deleted. Cloud Run reads them at start (--set-secrets): they never appear in the service's settings.
- The rest (Google client id, allowed emails, AI defaults) are plain settings (--env-vars-file, a gitignored file).
- Local-only AI addresses (your vLLM or Ollama on this PC) are left out: the cloud can't reach them.
- After a successful deploy, only the newest KEEP_IMAGES images of the app are kept in Artifact Registry (each deploy
  adds one, and stored images are paid for). Older revisions then can't be rolled back to.

No value is ever printed or put on a command line (gcloud reads them from stdin)."""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

SECRETS = ["DATABASE_URL", "SESSION_SECRET", "SECRET_KEY", "ANTHROPIC_API_KEY", "OPENAI_API_KEY"]
PLAIN = ["GOOGLE_CLIENT_ID", "ALLOWED_EMAILS", "ADMIN_EMAILS", "LLM_MODE", "CLAUDE_MODEL", "OPENAI_URL", "OPENAI_MODEL"]
REQUIRED = ["DATABASE_URL", "GOOGLE_CLIENT_ID", "SESSION_SECRET", "SECRET_KEY", "ALLOWED_EMAILS"]
LOCAL_ONLY_MODES = ("vllm", "ollama")
SERVICE = "tell"
KEEP_IMAGES = 5
# Where `gcloud run deploy --source` puts the images it builds
IMAGE = "{region}-docker.pkg.dev/{project}/cloud-run-source-deploy/" + SERVICE
RUN_FLAGS = [
    "--allow-unauthenticated", "--memory", "512Mi", "--cpu", "1", "--min-instances", "0", "--max-instances", "2",
    "--concurrency", "40", "--timeout", "300",
    # More CPU while an instance starts: the first visit after a quiet spell waits for that start (scale to zero)
    "--cpu-boost",
]  # fmt: skip


def read_env(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip().removeprefix("TELL_")] = v.strip().strip("'\"")
    return out


def secret_name(key: str) -> str:
    return "tell-" + key.lower().replace("_", "-")  # DATABASE_URL → tell-database-url


def plan(env: dict[str, str]) -> tuple[dict[str, str], dict[str, str]]:
    """(plain settings, secrets) to deploy, keyed by their TELL_ variable name. Exits if something required is missing."""
    missing = [k for k in REQUIRED if not env.get(k)]
    if missing:
        sys.exit(
            "Set these in tell-backend/.env before deploying: " + ", ".join("TELL_" + k for k in missing) + "\n"
            "(GOOGLE_CLIENT_ID: without it, anyone with the link would use your deck. See the README, Deploying.)"
        )
    plain = {"TELL_" + k: env[k] for k in PLAIN if env.get(k)}
    if env.get("LLM_MODE") in LOCAL_ONLY_MODES:
        plain["TELL_LLM_MODE"] = "fake"  # the cloud can't reach your PC: each user picks an AI in Settings
    secrets = {"TELL_" + k: env[k] for k in SECRETS if env.get(k)}
    return plain, secrets


def deploy_command(region: str, env_file: Path, secret_vars: list[str]) -> list[str]:
    mapping = ",".join(f"{v}={secret_name(v.removeprefix('TELL_'))}:latest" for v in secret_vars)
    return [
        "gcloud", "run", "deploy", SERVICE, "--source", ".", "--region", region,
        "--env-vars-file", str(env_file), "--set-secrets", mapping, *RUN_FLAGS,
    ]  # fmt: skip


def gcloud(*args: str, stdin: str | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    """Run gcloud; Google's busy moments (429, quota per minute exceeded) are waited out and retried."""
    for wait in (10, 30, 60, 0):
        r = subprocess.run(["gcloud", *args], input=stdin, capture_output=True, text=True, check=False)
        busy = r.returncode != 0 and ("429" in r.stderr or "RESOURCE_EXHAUSTED" in r.stderr)
        if not busy or not wait:
            break
        print(f"Google Cloud is busy (too many requests): trying again in {wait} s…", file=sys.stderr)
        time.sleep(wait)
    if check and r.returncode != 0:
        raise subprocess.CalledProcessError(r.returncode, r.args, r.stdout, r.stderr)
    return r


def old_images(listed: str, keep: int = KEEP_IMAGES) -> list[str]:
    """The digests to delete, from `gcloud artifacts docker images list` sorted newest first: all but the `keep` newest."""
    digests = list(dict.fromkeys(listed.split()))  # one line per digest; the same digest twice counts once
    return digests[keep:]


def prune_images(project: str, region: str) -> int:
    """Delete the app's images but the newest KEEP_IMAGES (the one just deployed is the newest). Returns how many."""
    image = IMAGE.format(region=region, project=project)
    listed = gcloud(
        "artifacts", "docker", "images", "list", image, "--sort-by=~CREATE_TIME", "--format=value(version)", check=False
    )
    if listed.returncode != 0:
        print(f"Couldn't list the old images, none deleted: {listed.stderr.strip()}", file=sys.stderr)
        return 0
    old = old_images(listed.stdout)
    for digest in old:
        gcloud("artifacts", "docker", "images", "delete", f"{image}@{digest}", "--delete-tags", "--quiet", check=False)
    return len(old)


def push_secret(name: str, value: str, account: str) -> str:
    """Create or update one secret; returns what was done (never the value)."""
    if gcloud("secrets", "describe", name, check=False).returncode != 0:
        gcloud("secrets", "create", name, "--replication-policy=automatic")
        done = "created"
    else:
        current = gcloud("secrets", "versions", "access", "latest", f"--secret={name}", check=False)
        if current.returncode == 0 and current.stdout == value:
            done = "unchanged"
        else:
            done = "updated"
    if done != "unchanged":
        old = gcloud("secrets", "versions", "list", name, "--filter=state=ENABLED", "--format=value(name)").stdout
        gcloud("secrets", "versions", "add", name, "--data-file=-", stdin=value)
        for v in old.split():
            gcloud("secrets", "versions", "disable", v.rsplit("/", 1)[-1], f"--secret={name}", check=False)
    # Cloud Run runs as the project's default compute account: let it read this secret (no-op if it already can)
    gcloud(
        "secrets", "add-iam-policy-binding", name, f"--member=serviceAccount:{account}",
        "--role=roles/secretmanager.secretAccessor", "--condition=None",
    )  # fmt: skip
    return done


def main() -> None:
    region = sys.argv[1] if len(sys.argv) > 1 else "europe-west1"
    backend = Path(__file__).resolve().parent.parent
    plain, secrets = plan(read_env(backend / ".env"))

    project = gcloud("config", "get", "project").stdout.strip()
    if not project:
        sys.exit("No gcloud project: run `gcloud config set project YOUR_PROJECT_ID` (README → Deploying).")
    number = gcloud("projects", "describe", project, "--format=value(projectNumber)").stdout.strip()
    account = f"{number}-compute@developer.gserviceaccount.com"
    gcloud("services", "enable", "secretmanager.googleapis.com")

    for var, value in secrets.items():
        name = secret_name(var.removeprefix("TELL_"))
        print(f"Secret {name}: {push_secret(name, value, account)}")

    env_file = backend / ".env.deploy.yaml"
    env_file.write_text("".join(f"{k}: {json.dumps(v)}\n" for k, v in plain.items()))
    os.chmod(env_file, 0o600)
    print(f"Plain settings: {', '.join(plain)}")

    cmd = deploy_command(region, env_file, list(secrets))
    code = subprocess.run(cmd, check=False, cwd=backend.parent).returncode
    if code == 0:
        n = prune_images(project, region)
        print(f"Old images deleted: {n} (the newest {KEEP_IMAGES} are kept)")
    sys.exit(code)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        # gcloud's own message (it never contains a secret value: those only go in on stdin)
        sys.exit(f"gcloud {' '.join(e.cmd[1:3])} failed:\n{e.stderr.strip()}")
