"""Networking tools."""

import socket
from ipaddress import ip_network
from uuid import uuid4

import netifaces

from pytest_xdocker.docker import docker


def get_host_ip():
    """Get an IP on this host.

    The function tries to use the IP bound to the docker0 interface
    which should be available on Linux and, if that fails, it defaults
    to the default
    en0-en9 interfaces which should be available on MacOS.
    """
    for interface in netifaces.interfaces():
        try:
            addr = netifaces.ifaddresses(interface)[2][0]["addr"]
            if addr != "127.0.0.1":
                return addr
        except (ValueError, KeyError):
            pass

    raise Exception("Network interfaces not found")


def get_open_port():
    """Get an unused port.

    There is a race condition where the port could be taken after this
    method closes the socket but before the consumer opens it. Since
    this is just for test fixtures I'm not worrying about that.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def _ipv4_subnet(name):
    output = docker.command("network").with_positionals(
        "inspect", "--format", "{{range .IPAM.Config}}{{.Subnet}} {{end}}", name,
    ).execute()
    return next(s for s in map(ip_network, output.split()) if s.version == 4)


def get_open_subnet(prefixlen=24, network=None):
    """Get an unused IPv4 subnet for a docker network.

    Docker allocates a probe network from its address pools, which skip
    the subnets of existing networks, and this returns the first subnet
    of `prefixlen` in it. Like get_open_port, another network could take
    the subnet before the consumer creates its own.

    When `network` already exists, this returns its subnet instead, so a
    stack left running by an earlier session keeps its addresses.
    """
    networks = docker.command("network")
    if network and networks.with_positionals("ls", "--quiet", "--filter", f"name=^{network}$").execute().strip():
        return _ipv4_subnet(network)

    name = f"pytest-xdocker-{uuid4().hex}"
    networks.with_positionals("create", name).execute()
    try:
        subnet = _ipv4_subnet(name)
    finally:
        networks.with_positionals("rm", name).execute()

    return next(subnet.subnets(new_prefix=prefixlen))
