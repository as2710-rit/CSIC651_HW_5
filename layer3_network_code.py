#!/usr/bin/env python3
"""Mininet network for CSCI-651 Homework 5.


Every interface gets an explicit address and mask from :mod:`subnet_plan`.

* ``--task 2`` (default): addresses only, no routes. Hosts reach their own
  LAN and router; other LANs are unreachable.
* ``--task 3``: adds ``route add -net ... gw ...`` on every host and router and
  turns on IP forwarding, so every host reaches every other host.

Must be run as root on Linux with Mininet installed::

    sudo python3 layer3_network_code.py --task 3
"""

import argparse

from mininet.cli import CLI
from mininet.log import info, setLogLevel
from mininet.net import Mininet
from mininet.node import OVSBridge
from mininet.topo import Topo

from subnet_plan import BACKBONE, LANS, host_ips, router_lan_ip

#: LAN name -> switch name (Mininet derives switch IDs from the digits).
LAN_SWITCH = {"A": "s1", "B": "s2", "C": "s3"}
#: Switch that joins the three routers.
BACKBONE_SWITCH = "s4"


class Layer3Topo(Topo):
    """Three routers, each with a two-host LAN, joined by a backbone."""

    def build(self):
        """Create the hosts, routers, switches and links."""
        backbone = self.addSwitch(BACKBONE_SWITCH)
        for lan in sorted(LANS):
            switch = self.addSwitch(LAN_SWITCH[lan])
            router = self.addHost(f"r{lan}", ip=None)
            # eth0: router's LAN side, eth1: router's backbone side.
            self.addLink(router, switch, intfName1=f"r{lan}-eth0",
                         params1={"ip": router_lan_ip(lan)})
            self.addLink(router, backbone, intfName1=f"r{lan}-eth1",
                         params1={"ip": f"{LANS[lan]['backbone_ip']}/"
                                        f"{BACKBONE.prefixlen}"})
            for i, ip in enumerate(host_ips(lan), start=1):
                host = self.addHost(f"h{lan}{i}", ip=ip)
                self.addLink(host, switch)


def route_cmd(net, gateway):
    """Return the ``route add`` command that sends ``net`` via ``gateway``."""
    return (f"route add -net {net.network_address} netmask {net.netmask} "
            f"gw {gateway}")


def add_routes(net):
    """Task 3: add static routes on every host and router.

    Hosts send every other LAN and the backbone to their own router.
    Routers forward every other LAN to that LAN's router on the backbone.
    """
    for lan in sorted(LANS):
        gateway = router_lan_ip(lan).split("/")[0]
        others = [LANS[o]["net"] for o in sorted(LANS) if o != lan]
        for i in range(1, 3):
            host = net.get(f"h{lan}{i}")
            for dest in others + [BACKBONE]:
                host.cmd(route_cmd(dest, gateway))

        router = net.get(f"r{lan}")
        router.cmd("sysctl -w net.ipv4.ip_forward=1")
        for other in sorted(LANS):
            if other != lan:
                router.cmd(route_cmd(LANS[other]["net"],
                                     LANS[other]["backbone_ip"]))


def show_routes(net):
    """Print the routing table of every node."""
    for node in net.hosts:
        info(f"\n*** Routing table of {node.name}\n")
        info(node.cmd("route -n"))


def run_tests(net, task):
    """Run pingall, plus ping and traceroute across LANs for Task 3."""
    info("\n*** pingall\n")
    loss = net.pingAll()
    # Without routes only same-LAN pings succeed: 18 of 72, so 75% loss.
    expected = 0 if task == 3 else 75
    info(f"\n*** pingall result: {'PASS' if loss == expected else 'FAIL'} "
         f"({loss}% packet loss)\n")
    for lan in sorted(LANS):
        for other in sorted(LANS):
            if other == lan:
                continue
            target = LANS[other]["backbone_ip"]
            reply = net.get(f"r{lan}").cmd(f"ping -c 1 {target}")
            ok = " 0% packet loss" in reply
            info(f"\n*** r{lan} -> {target} (backbone): "
                 f"{'PASS' if ok else 'FAIL'}\n")
    if task != 3:
        return
    for src, dst in (("hA1", "hB1"), ("hA1", "hC1"), ("hB2", "hC2")):
        dst_ip = net.get(dst).IP()
        for cmd in (f"ping -c 3 {dst_ip}", f"traceroute -n {dst_ip}"):
            info(f"\n*** {src}: {cmd}\n")
            info(net.get(src).cmd(cmd))


def main():
    """Parse arguments, build the network, configure it and test it."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--task", type=int, choices=(2, 3), default=2,
                        help="2: addresses only, 3: also add static routes")
    parser.add_argument("--no-cli", action="store_true",
                        help="exit after the tests instead of opening the CLI")
    args = parser.parse_args()

    setLogLevel("info")
    net = Mininet(topo=Layer3Topo(), switch=OVSBridge, controller=None)
    net.start()
    try:
        if args.task == 3:
            add_routes(net)
        show_routes(net)
        run_tests(net, args.task)
        if not args.no_cli:
            CLI(net)
    finally:
        net.stop()


if __name__ == "__main__":
    main()
