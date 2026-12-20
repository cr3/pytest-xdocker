"""Integration tests for the network module."""

from ipaddress import ip_network
from uuid import uuid4

import pytest

from pytest_xdocker.docker import docker
from pytest_xdocker.network import get_open_subnet


def _network_names():
    return docker.command("network").with_positionals("ls", "--format", "{{.Name}}").execute().split()


def _network_subnets():
    return [
        ip_network(subnet)
        for name in _network_names()
        for subnet in docker.command("network").with_positionals(
            "inspect", "--format", "{{range .IPAM.Config}}{{.Subnet}} {{end}}", name,
        ).execute().split()
    ]


def test_get_open_subnet_returns_prefixlen():
    """The subnet should have the requested prefix length."""
    assert get_open_subnet(prefixlen=26).prefixlen == 26


def test_get_open_subnet_overlaps_no_network():
    """The subnet should not overlap the subnet of any existing network."""
    subnet = get_open_subnet()
    assert not any(subnet.overlaps(other) for other in _network_subnets())


def test_get_open_subnet_removes_probe_network():
    """The probe network should be removed."""
    get_open_subnet()
    assert not any(name.startswith("pytest-xdocker-") for name in _network_names())


def test_get_open_subnet_rejects_prefixlen_larger_than_pool():
    """A prefix shorter than Docker allocates should raise, not return a smaller subnet."""
    with pytest.raises(ValueError):
        get_open_subnet(prefixlen=8)


def test_get_open_subnet_returns_subnet_of_existing_network():
    """The subnet of an existing network should be returned, so a running stack keeps its addresses."""
    name = f"test-{uuid4().hex}"
    subnet = get_open_subnet()
    networks = docker.command("network")
    networks.with_positionals("create", "--subnet", str(subnet), name).execute()
    try:
        assert get_open_subnet(network=name) == subnet
    finally:
        networks.with_positionals("rm", name).execute()


def test_get_open_subnet_probes_when_network_missing():
    """A network that doesn't exist should get a subnet that overlaps no existing network."""
    subnet = get_open_subnet(network=f"test-{uuid4().hex}")
    assert not any(subnet.overlaps(other) for other in _network_subnets())
