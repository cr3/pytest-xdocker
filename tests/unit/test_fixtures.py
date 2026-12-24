"""Unit tests for the fixtures module."""

from pytest_xdocker.compose import get_compose_project
from pytest_xdocker.process import Process


def test_process(process):
    """The process fixture should be a Process instance."""
    assert isinstance(process, Process)


def test_compose_project(compose_project, request):
    """The compose_project fixture should be named after the checkout's root."""
    assert compose_project == get_compose_project(request.config.rootpath)
