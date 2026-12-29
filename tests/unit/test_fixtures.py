"""Unit tests for the fixtures module."""

import pytest

from pytest_xdocker.compose import get_compose_project_name
from pytest_xdocker.process import Process

pytest_plugins = ["pytester"]


@pytest.fixture
def checkout(pytester):
    """Pytester directory as a checkout with a compose file, its override, and a plugin defining compose_env."""
    for filename in ["config.ini", "compose.yml", "compose.prod.yml"]:
        pytester.path.joinpath(filename).touch()
    pytester.makepyfile(
        project="""
        import pytest

        @pytest.fixture(scope="session")
        def compose_env():
            return {"A": "1", "B": "2"}
        """
    )
    pytester.syspathinsert()
    return pytester


def test_process(process):
    """The process fixture should be a Process instance."""
    assert isinstance(process, Process)


def test_compose_project_name(compose_project_name, request):
    """The compose_project_name fixture should be named after the checkout's root."""
    assert compose_project_name == get_compose_project_name(request.config.rootpath)


def test_compose_env_file(checkout):
    """The compose_env_file fixture should contain the variables of the project's compose_env."""
    checkout.makepyfile("""
        def test_env_file(compose_env_file):
            assert compose_env_file.read_text() == "A=1\\nB=2\\n"
    """)

    checkout.runpytest_inprocess("-p", "project").assert_outcomes(passed=1)


def test_compose_server(checkout):
    """The compose_server fixture should build the checkout's compose file in its own project."""
    checkout.makepyfile("""
        def test_server(compose_server, compose_project_name, compose_env_file, request):
            server = compose_server("ready")
            assert server.project == compose_project_name
            assert server.env_file == compose_env_file
            assert server.compose_files == [request.config.rootpath / "compose.yml"]
            assert server.build is True
            assert server.pull is None
    """)

    checkout.runpytest_inprocess("-p", "project").assert_outcomes(passed=1)


def test_compose_server_no_build(checkout):
    """The compose_server fixture should use the images built earlier with --compose-no-build."""
    checkout.makepyfile("""
        from pytest_xdocker.docker import PullPolicy

        def test_server(compose_server):
            server = compose_server("ready")
            assert server.build is False
            assert server.pull is PullPolicy.MISSING
    """)

    checkout.runpytest_inprocess("-p", "project", "--compose-no-build").assert_outcomes(passed=1)
