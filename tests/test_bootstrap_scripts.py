import os
import shutil
import stat
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_script(script: Path, *arguments: str, env: dict[str, str] | None = None):
    return subprocess.run(
        [str(script), *arguments],
        capture_output=True,
        check=False,
        env=env,
        text=True,
    )


def make_secret_project(tmp_path: Path) -> tuple[Path, Path]:
    project = tmp_path / "project"
    (project / "scripts").mkdir(parents=True)
    (project / "config").mkdir()
    shutil.copy(PROJECT_ROOT / "scripts/bootstrap-secrets.sh", project / "scripts")
    shutil.copy(PROJECT_ROOT / "config/mise.local.toml.tpl", project / "config")
    (project / ".gitignore").write_text("mise.local.toml\n")
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    return project, project / "scripts/bootstrap-secrets.sh"


def make_fake_op(tmp_path: Path) -> Path:
    binary_directory = tmp_path / "bin"
    binary_directory.mkdir()
    binary = binary_directory / "op"
    binary.write_text(
        """#!/bin/sh
set -eu
input=
output=
while [ \"$#\" -gt 0 ]; do
    case \"$1\" in
        --in-file) input=$2; shift 2 ;;
        --out-file) output=$2; shift 2 ;;
        *) shift ;;
    esac
done
sed 's#{{ op://prj_nakamadevs_nd_flowy/development/WF_API_KEY }}#test-only-value#' \"$input\" > \"$output\"
"""
    )
    binary.chmod(0o755)
    return binary_directory


def test_secret_bootstrap_dry_run_does_not_create_file(tmp_path: Path):
    project, script = make_secret_project(tmp_path)

    result = run_script(script, "--dry-run")

    assert result.returncode == 0
    assert not (project / "mise.local.toml").exists()


def test_secret_bootstrap_is_idempotent(tmp_path: Path):
    project, script = make_secret_project(tmp_path)
    binary_directory = make_fake_op(tmp_path)
    env = os.environ.copy()
    env["PATH"] = f"{binary_directory}:{env['PATH']}"

    first = run_script(script, env=env)
    first_content = (project / "mise.local.toml").read_bytes()
    shutil.rmtree(binary_directory)
    second = run_script(script, env=env)

    assert first.returncode == 0
    assert second.returncode == 0
    assert (project / "mise.local.toml").read_bytes() == first_content
    assert stat.S_IMODE((project / "mise.local.toml").stat().st_mode) == 0o600


def test_secret_dry_run_does_not_change_existing_file(tmp_path: Path):
    project, script = make_secret_project(tmp_path)
    target = project / "mise.local.toml"
    target.write_text('[env]\nWF_API_KEY = "test-only-value"\n')
    target.chmod(0o644)

    result = run_script(script, "--dry-run")

    assert result.returncode == 0
    assert stat.S_IMODE(target.stat().st_mode) == 0o644


def make_appdata_project(tmp_path: Path) -> tuple[Path, Path, Path]:
    project = tmp_path / "project"
    scripts = project / "scripts"
    scripts.mkdir(parents=True)
    shutil.copy(PROJECT_ROOT / "scripts/bootstrap-appdata.sh", scripts)
    icloud_documents = tmp_path / "iCloud Documents"
    icloud_documents.mkdir()
    return project, scripts / "bootstrap-appdata.sh", icloud_documents


def appdata_environment(icloud_documents: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["ND_FLOWY_ICLOUD_DOCUMENTS_ROOT"] = str(icloud_documents)
    return env


def test_appdata_dry_run_does_not_create_paths(tmp_path: Path):
    project, script, icloud_documents = make_appdata_project(tmp_path)

    result = run_script(script, "--dry-run", env=appdata_environment(icloud_documents))

    assert result.returncode == 0
    assert not (project / ".appdata").exists()
    assert not (icloud_documents / "appdata/nd-flowy").exists()


def test_appdata_bootstrap_is_idempotent(tmp_path: Path):
    project, script, icloud_documents = make_appdata_project(tmp_path)
    env = appdata_environment(icloud_documents)

    first = run_script(script, env=env)
    second = run_script(script, env=env)

    assert first.returncode == 0
    assert second.returncode == 0
    assert (project / ".appdata").is_symlink()
    assert (project / ".appdata").resolve() == icloud_documents / "appdata/nd-flowy"


def test_appdata_bootstrap_allows_icloud_root_link(tmp_path: Path):
    project, script, icloud_documents = make_appdata_project(tmp_path)
    linked_documents = tmp_path / "linked-documents"
    linked_documents.symlink_to(icloud_documents)

    result = run_script(script, "--dry-run", env=appdata_environment(linked_documents))

    assert result.returncode == 0
    assert not (project / ".appdata").exists()


def test_appdata_bootstrap_refuses_legacy_database(tmp_path: Path):
    project, script, icloud_documents = make_appdata_project(tmp_path)
    legacy_database = project / "workflowy_flow.db"
    legacy_database.write_bytes(b"existing-data")

    result = run_script(script, env=appdata_environment(icloud_documents))

    assert result.returncode == 1
    assert legacy_database.read_bytes() == b"existing-data"
    assert not (project / ".appdata").exists()


def test_appdata_bootstrap_refuses_wrong_link(tmp_path: Path):
    project, script, icloud_documents = make_appdata_project(tmp_path)
    wrong_target = tmp_path / "wrong-target"
    wrong_target.mkdir()
    (project / ".appdata").symlink_to(wrong_target)

    result = run_script(script, env=appdata_environment(icloud_documents))

    assert result.returncode == 1
    assert (project / ".appdata").readlink() == wrong_target


def test_appdata_bootstrap_refuses_linked_appdata_parent(tmp_path: Path):
    project, script, icloud_documents = make_appdata_project(tmp_path)
    wrong_target = tmp_path / "wrong-target"
    wrong_target.mkdir()
    (icloud_documents / "appdata").symlink_to(wrong_target)

    result = run_script(script, "--dry-run", env=appdata_environment(icloud_documents))

    assert result.returncode == 1
    assert not (project / ".appdata").exists()
