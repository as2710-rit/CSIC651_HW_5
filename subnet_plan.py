"""Addressing plan for CSCI-651 Homework 5 (Task 1).

The space 20.10.172.0/24 is split largest-first so every block is aligned:

* LAN B (>= 75 hosts) -> 20.10.172.0/25   (126 usable)
* LAN A (>= 50 hosts) -> 20.10.172.128/26 (62 usable)
* LAN C (>= 20 hosts) -> 20.10.172.192/27 (30 usable)

The routers share the backbone 20.10.100.0/24. In each LAN the router takes
the first usable address and the two hosts take the next two.

Run ``python3 subnet_plan.py`` to print the Task 1 table and check the plan.
"""

import ipaddress

#: Backbone that connects routers A, B and C.
BACKBONE = ipaddress.ip_network("20.10.100.0/24")

#: Per-LAN plan: subnet, minimum host count, router backbone address.
LANS = {
    "A": {"net": ipaddress.ip_network("20.10.172.128/26"), "min_hosts": 50,
          "backbone_ip": ipaddress.ip_address("20.10.100.1")},
    "B": {"net": ipaddress.ip_network("20.10.172.0/25"), "min_hosts": 75,
          "backbone_ip": ipaddress.ip_address("20.10.100.2")},
    "C": {"net": ipaddress.ip_network("20.10.172.192/27"), "min_hosts": 20,
          "backbone_ip": ipaddress.ip_address("20.10.100.3")},
}


def usable(net):
    """Return the list of usable host addresses in ``net``."""
    return list(net.hosts())


def router_lan_ip(lan):
    """Return the router's LAN interface address as ``a.b.c.d/len``."""
    net = LANS[lan]["net"]
    return f"{usable(net)[0]}/{net.prefixlen}"


def host_ips(lan):
    """Return the two host addresses of ``lan`` as ``a.b.c.d/len`` strings."""
    net = LANS[lan]["net"]
    return [f"{ip}/{net.prefixlen}" for ip in usable(net)[1:3]]


def check_plan():
    """Assert the plan meets the Task 1 constraints."""
    space = ipaddress.ip_network("20.10.172.0/24")
    nets = [lan["net"] for lan in LANS.values()]
    for name, lan in LANS.items():
        assert lan["net"].subnet_of(space), name
        assert len(usable(lan["net"])) >= lan["min_hosts"], name
        assert lan["backbone_ip"] in BACKBONE, name
    for i, a in enumerate(nets):
        for b in nets[i + 1:]:
            assert not a.overlaps(b), (a, b)


def task1_table():
    """Return the Task 1 table (mask, network, smallest, highest IP)."""
    rows = ["LAN  Subnet Mask      Network Address  Smallest IP     "
            "Highest IP"]
    for name in sorted(LANS):
        net = LANS[name]["net"]
        hosts = usable(net)
        rows.append(f"{name:<4} {str(net.netmask):<16} "
                    f"{str(net.network_address):<16} {str(hosts[0]):<15} "
                    f"{hosts[-1]}")
    return "\n".join(rows)


if __name__ == "__main__":
    check_plan()
    print(task1_table())
