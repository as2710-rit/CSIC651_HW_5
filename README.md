# CSCI-651 Homework 5: Mininet Network

Three routers (rA, rB, rC), each with a two-host LAN, joined by the backbone
20.10.100.0/24. LAN addresses come from 20.10.172.0/24 (see `subnet_plan.py`).

## Files

| File | Purpose |
|---|---|
| `subnet_plan.py` | Task 1 addressing plan; run it to print the table and check it |
| `layer3_network_code.py` | Tasks 2 and 3: builds the network in Mininet homework |

## How to run

Mininet needs Linux and root, for example the Mininet VM or Ubuntu:

```bash
sudo apt install mininet traceroute net-tools
```

On a Mac, run it in a Lima VM and copy the code in:

Install Mininet through : http://mininet.org/download/ by following the necessary instructions.

```bash
limactl start --name=mininet --mount-none template:ubuntu-24.04
limactl copy layer3_network_code.py subnet_plan.py mininet:/tmp/
limactl shell --workdir=/tmp mininet
```

Print the subnet table (optional, as the network table is mentioned in the report already :)) (any OS):

```bash
python3 subnet_plan.py
```

Task 2 (addresses only, no routes: only same-LAN hosts reach each other):

```bash
sudo python3 layer3_network_code.py --task 2
```

Task 3 (static routes on hosts and routers: everything reaches everything):

```bash
sudo python3 layer3_network_code.py --task 3
```

Each run prints every routing table, runs `pingall` (and for Task 3, `ping` and
`traceroute` between LANs), then opens the Mininet CLI. Add `--no-cli` to exit
right after the tests.

## Command-line examples inside the Mininet CLI

```
mininet> pingall
mininet> hA1 ping -c 3 20.10.172.2
mininet> hA1 traceroute -n 20.10.172.194
mininet> rA route -n
```

If a run is interrupted, clean up with `sudo mn -c`.

## Rebuilding the documentation PDF

```bash
sphinx-build -b latex docs docs/_build/latex && make -C docs/_build/latex
```
