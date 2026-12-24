"""Unit tests for the fixtures module."""

from pytest_xdocker.compose import get_compose_project_name
from pytest_xdocker.process import Process


def test_process(process):
    """The process fixture should be a Process instance."""
    assert isinstance(process, Process)


def test_compose_project_name(compose_project_name, request):
    """The compose_project_name fixture should be named after the checkout's root."""
    assert compose_project_name == get_compose_project_name(request.config.rootpath)
