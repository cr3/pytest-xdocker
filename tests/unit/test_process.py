"""Unit tests for the process module."""

import logging
import platform
from typing import ClassVar
from unittest.mock import Mock

import pytest
from hamcrest import (
    assert_that,
    contains_string,
    has_item,
    has_properties,
)
from xprocess import ProcessStarter

from pytest_xdocker.process import (
    Process,
    ProcessConfig,
    ProcessStarterUntilExit,
)


def test_process_startup_failure(tmp_path, unique):
    """If process start fails, log the content of the process."""

    def prepare_func(controldir, *args, **kwargs):
        shell = "powershell" if platform.system() == "Windows" else "sh"

        class Starter(ProcessStarter):
            args: ClassVar = [
                shell,
                "-c",
                'echo "Booting..."; sleep 5; echo "Ready!"',
            ]
            pattern = "Ready!"
            timeout = 3.0

        return Starter(controldir, *args, **kwargs)

    config = ProcessConfig(tmp_path)
    process = Process(config=config)
    with pytest.raises(TimeoutError):
        process.ensure(unique("text"), prepare_func)

    # Pytest adds handlers keeping records we can check.
    assert_that(
        logging.getLogger().handlers,
        has_item(
            has_properties(
                records=has_item(
                    has_properties(message=contains_string("Booting...")),
                )
            ),
        ),
    )


def test_process_exit_before_pattern(tmp_path, unique):
    """If the process exits before matching its pattern, stop waiting."""

    def prepare_func(controldir, *args, **kwargs):
        class Starter(ProcessStarterUntilExit):
            args: ClassVar = ["sh", "-c", 'echo "Failed"; exit 1']
            pattern = "Ready!"
            timeout = 60.0

        return Starter(controldir, *args, **kwargs)

    config = ProcessConfig(tmp_path)
    process = Process(config=config)
    with pytest.raises(RuntimeError, match="exited"):
        process.ensure(unique("text"), prepare_func)


def test_process_preparation_failure(tmp_path, unique):
    """Failing the prep produces no log file to read, should ignore."""

    class Expected(Exception):
        """Raise me."""

    def prepare_func(*args, **kwargs):
        raise Expected()

    config = ProcessConfig(tmp_path)
    process = Process(config=config)
    with pytest.raises(Expected):
        process.ensure(unique("text"), prepare_func)


@pytest.mark.parametrize(
    "xrestart, expected",
    [
        (None, False),
        ([], True),
        (["svc"], True),
        (["other"], False),
    ],
)
def test_process_restart_requested(tmp_path, xrestart, expected):
    """Restart should be requested by --xrestart alone or with the name."""
    config = ProcessConfig(tmp_path)
    config.option = Mock(xrestart=xrestart)

    assert Process(config=config).restart_requested("svc") is expected
