"""Unit tests for the compose module."""

from unittest.mock import Mock

import pytest

from pytest_xdocker.compose import ComposeServer, PullPolicy, find_compose_files, get_compose_project_name
from pytest_xdocker.xdocker import xdocker


@pytest.mark.parametrize(
    "directory, expected",
    [
        ("/src/taramail", "taramail-test"),
        ("/src/Taramail_SSO", "taramail_sso-test"),
        ("/src/taramail.bak", "taramail-bak-test"),
        ("/src/.taramail", "taramail-test"),
    ],
)
def test_get_compose_project_name(directory, expected):
    """The project name should be the directory's name in the characters compose accepts."""
    assert get_compose_project_name(directory) == expected


def test_find_compose_files_overrides(tmp_path):
    """Finding compose files should order overrides after the base file."""
    for filename in ["compose.override.yml", "compose.yml", "other.yml"]:
        (tmp_path / filename).touch()

    result = find_compose_files(tmp_path)

    assert result == [tmp_path / "compose.yml", tmp_path / "compose.override.yml"]


def test_find_compose_files_parent(tmp_path):
    """Finding compose files should look up in parent directories."""
    (tmp_path / "docker-compose.yml").touch()
    child = tmp_path / "a" / "b"
    child.mkdir(parents=True)

    result = find_compose_files(child)

    assert result == [tmp_path / "docker-compose.yml"]


def test_find_compose_files_not_found(tmp_path):
    """Finding compose files should raise when there are none."""
    with pytest.raises(FileNotFoundError):
        find_compose_files(tmp_path)


def test_compose_server_prepare_func():
    """Preparing a compose server should start the service with up, with its project, env file and files."""
    server = ComposeServer("ready", project="p", env_file="env", compose_files=["a.yml", "b.yml"], timeout=1)

    result = server.prepare_func(Mock(basename="svc"))

    assert list(result.args) == [
        *xdocker.compose(),
        "--project-name", "p",
        "--env-file", "env",
        "--file", "a.yml",
        "--file", "b.yml",
        "up",
        "--build",
        "svc",
    ]
    assert result.pattern == "ready"
    assert result.timeout == 1


def test_compose_server_prepare_func_recreate():
    """Preparing a compose server to restart should recreate only the service."""
    server = ComposeServer("ready", project="p")
    server.recreate = True

    result = server.prepare_func(Mock(basename="svc"))

    assert list(result.args) == [
        *xdocker.compose(),
        "--project-name", "p",
        "up",
        "--build",
        "--force-recreate",
        "--no-deps",
        "svc",
    ]


def test_compose_server_prepare_func_default_project():
    """Preparing a compose server without a project should let compose pick it."""
    server = ComposeServer("ready")

    result = server.prepare_func(Mock(basename="svc"))

    assert "--project-name" not in result.args


@pytest.mark.parametrize(
    "build, pull, expected",
    [
        (True, None, ["--build"]),
        (False, None, ["--no-build"]),
        (None, None, []),
        (False, PullPolicy.MISSING, ["--no-build", "--pull=missing"]),
        (True, PullPolicy.ALWAYS, ["--build", "--pull=always"]),
        (None, PullPolicy.NEVER, ["--pull=never"]),
        (False, "missing", ["--no-build", "--pull=missing"]),
    ],
)
def test_compose_server_prepare_func_build_pull(build, pull, expected):
    """Preparing a compose server should build and pull as asked, with a policy or its value."""
    server = ComposeServer("ready", project="p", build=build, pull=pull)

    result = server.prepare_func(Mock(basename="svc"))

    assert list(result.args) == [*xdocker.compose(), "--project-name", "p", "up", *expected, "svc"]


def test_compose_server_prepare_func_recreate_no_build():
    """Preparing a compose server to restart without building should keep --no-build."""
    server = ComposeServer("ready", project="p", build=False, pull=PullPolicy.MISSING)
    server.recreate = True

    result = server.prepare_func(Mock(basename="svc"))

    assert list(result.args) == [
        *xdocker.compose(),
        "--project-name", "p",
        "up",
        "--no-build",
        "--pull=missing",
        "--force-recreate",
        "--no-deps",
        "svc",
    ]


def test_compose_server_invalid_pull():
    """A compose server should reject an unknown pull policy."""
    with pytest.raises(ValueError, match="is not a valid PullPolicy"):
        ComposeServer("ready", pull="sometimes")
