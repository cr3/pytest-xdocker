"""Docker compose server."""

import json
import re
from contextlib import contextmanager
from pathlib import Path

from pytest_xdocker.docker import DockerContainer, PullPolicy, docker
from pytest_xdocker.process import ProcessData, ProcessServer
from pytest_xdocker.xdocker import xdocker

COMPOSE_FILENAMES = ["docker-compose.yml", "compose.yaml", "compose.yml"]


def get_compose_project_name(directory, suffix="test"):
    """Compose project name for the tests of the checkout in directory.

    The directory's name, in the characters compose accepts, so checkouts
    don't share containers.

    >>> get_compose_project_name("/src/taramail.bak")
    'taramail-bak-test'
    """
    name = re.sub(r"[^a-z0-9_-]", "-", Path(directory).name.lower()).lstrip("-_")
    return f"{name}-{suffix}"


def find_compose_files(directory):
    """Find the compose file and its overrides, looking up from directory.

    :param directory: Directory where to start looking up.
    :return: Compose files ordered so overrides come after the base file,
        ie compose.yml then compose.override.yml.
    """
    directory = Path(directory)
    for parent in [directory, *directory.parents]:
        for filename in COMPOSE_FILENAMES:
            path = parent / filename
            if path.exists():
                return sorted(parent.glob(f"{path.stem}.*"), key=lambda p: len(p.name))

    raise FileNotFoundError(f"Docker compose file not found from {directory}")


class ComposeServer(ProcessServer):
    """Server for a docker compose service.

    :param pattern: Pattern in the service output when it is ready.
    :param project: Compose project name, defaults to the one compose picks
        from COMPOSE_PROJECT_NAME, the compose files or their directory.
    :param env_file: Optional compose env file.
    :param compose_files: Optional compose files, see `find_compose_files`.
    :param timeout: Seconds to wait for the pattern.
    :param build: True to build the images first (--build), False to never
        build them (--no-build), for instance to test images built earlier,
        or None to let compose decide.
    :param pull: A `PullPolicy`, or its value, for when to pull the images
        (--pull), or None to let compose decide.
    """

    def __init__(
        self,
        pattern,
        project=None,
        env_file=None,
        compose_files=None,
        timeout=180,
        build=True,
        pull=None,
        **kwargs,
    ):
        """Init."""
        super().__init__(**kwargs)
        self.pattern = pattern
        self.project = project
        self.env_file = env_file
        self.compose_files = compose_files
        self.timeout = timeout
        self.build = build
        self.pull = None if pull is None else PullPolicy(pull)
        self.recreate = False

    def __repr__(self):
        return f"{self.__class__.__name__}(pattern={self.pattern!r}, project={self.project!r})"

    def full_name(self, name):
        """Return the container name of the service."""
        return f"{self.project}-{name}-1"

    def compose(self, base=xdocker):
        """Return the compose command with the project, env file and files."""
        compose = base.compose()
        if self.project:
            compose = compose.with_project_name(self.project)
        if self.env_file:
            compose = compose.with_env_file(self.env_file)
        for file in self.compose_files or []:
            compose = compose.with_file(file)

        return compose

    def prepare_func(self, controldir):
        """Prepare the function to run the compose service."""
        command = self.compose().up(controldir.basename)
        if self.build is True:
            command = command.with_build()
        elif self.build is False:
            command = command.with_no_build()
        if self.pull is not None:
            command = command.with_pull(self.pull)
        if self.recreate:
            command = command.with_force_recreate().with_optionals("--no-deps")

        return ProcessData(self.pattern, command, timeout=self.timeout)

    @contextmanager
    def run(self, name, restart=None):
        """Run the compose service and yield its `DockerContainer`."""
        if restart is None:
            restart = self.process.restart_requested(name)
        self.recreate = bool(restart)
        with super().run(name, restart):
            if self.project is None:
                # xdocker only supports run and up.
                config = self.compose(docker).with_positionals("config", "--format", "json").execute()
                self.project = json.loads(config)["name"]
            yield DockerContainer(self.full_name(name), network=f"{self.project}_default")
