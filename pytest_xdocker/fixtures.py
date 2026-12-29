"""XProcess fixtures."""

from functools import partial

import pytest

from pytest_xdocker.compose import ComposeServer, find_compose_files, get_compose_project_name
from pytest_xdocker.docker import PullPolicy
from pytest_xdocker.process import Process, get_root_dir


@pytest.fixture(scope="session")
def compose_project_name(request):
    """Compose project name for the tests of this checkout, like taramail-test."""
    return get_compose_project_name(get_root_dir(request.config))


@pytest.fixture(scope="session")
def compose_env():
    """Variables of the compose env file, which projects override."""
    return {}


@pytest.fixture(scope="session")
def compose_env_file(compose_env, request):
    """Compose env file of `compose_env`, kept in the pytest cache for troubleshooting."""
    env_file = request.config.cache.mkdir("xdocker") / "env"
    env_file.write_text("".join(f"{k}={v}\n" for k, v in compose_env.items()))
    return env_file


@pytest.fixture(scope="session")
def compose_server(compose_project_name, compose_env_file, process, request):
    """`ComposeServer` factory for the checkout's compose file.

    Builds the images from source, or with --compose-no-build uses the
    images built earlier, pulling the missing ones.
    """
    no_build = request.config.getoption("compose_no_build")
    return partial(
        ComposeServer,
        project=compose_project_name,
        env_file=compose_env_file,
        compose_files=find_compose_files(get_root_dir(request.config))[:1],
        build=not no_build,
        pull=PullPolicy.MISSING if no_build else None,
        process=process,
    )


@pytest.fixture(scope="session")
def process(request):
    """Initiliaze XProcess."""
    return Process(config=request.config)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Workaround pyest-xprocess trying to read from closed logfiles."""
    logfiles = getattr(item.config, "_extlogfiles", None)
    if logfiles is not None:  # pragma: no cover
        for name, logfile in {**logfiles}.items():
            if logfile.closed:
                del logfiles[name]
    yield


def pytest_addoption(parser):
    """Add pytest options."""
    # Extends pytest_xprocess.pytest_addoption
    group = parser.getgroup("xprocess")
    group.addoption(
        "--xrestart",
        metavar="NAME",
        nargs="*",
        help="restart named processes on the next run",
    )
    parser.addoption(
        "--compose-no-build",
        action="store_true",
        help="use the compose images built earlier instead of building them",
    )
