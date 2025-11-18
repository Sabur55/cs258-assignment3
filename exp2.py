#!/usr/bin/env python3

from mininet.topo import Topo
from mininet.net import Mininet
from mininet.node import OVSKernelSwitch
from mininet.link import TCLink
from mininet.log import setLogLevel, info


class Exp2Topo(Topo):
    def build(self):
        h1 = self.addHost("h1")
        h2 = self.addHost("h2")
        h3 = self.addHost("h3")

        s1 = self.addSwitch("s1", cls=OVSKernelSwitch)
        s2 = self.addSwitch("s2", cls=OVSKernelSwitch)

        # h1-eth0 <-> s1-eth3
        self.addLink(h1, s1, intfName1="h1-eth0", intfName2="s1-eth3")

        # h2-eth0 <-> s1-eth2
        self.addLink(h2, s1, intfName1="h2-eth0", intfName2="s1-eth2")

        # s1-eth1 <-> s2-eth1
        self.addLink(s1, s2, intfName1="s1-eth1", intfName2="s2-eth1")

        # s2-eth2 <-> h3-eth0
        self.addLink(s2, h3, intfName1="s2-eth2", intfName2="h3-eth0")


def run():
    topo = Exp2Topo()

    info(">>> Creating Mininet network\n")
    net = Mininet(
        topo=topo,
        switch=OVSKernelSwitch,
        link=TCLink,
        controller=None,
        autoSetMacs=True,
        autoStaticArp=True,
    )

    net.start()
    info(">>> Net started\n")

    h1 = net.get("h1")
    h2 = net.get("h2")
    h3 = net.get("h3")
    s1 = net.get("s1")

    dest_ip = h3.IP()  # e.g. 10.0.0.3

    info(">>> Running BEFORE pings\n")
    # BEFORE installing flows
    with open("result2.txt", "w") as f:
        f.write("=== Before installing flows ===\n\n")
        f.write("Ping h1 -> h3:\n")
        f.write(h1.cmd(f"ping -c 1 -w 1 {dest_ip}") + "\n")
        f.write("Ping h2 -> h3:\n")
        f.write(h2.cmd(f"ping -c 1 -w 1 {dest_ip}") + "\n")

    info(">>> Before pings done, installing flows on s1\n")

    # Install required flows on s1
    # Assuming Mininet assigns:
    #  port 1: s1-eth1 (to s2)
    #  port 2: s1-eth2 (to h2)
    #  port 3: s1-eth3 (to h1)
    #
    # Requirement:
    #  - drop all flows coming in from s1-eth2
    #  - forward flows coming in from s1-eth1 to s1-eth3

    drop_cmd = 'ovs-ofctl add-flow s1 "in_port=2,actions=drop"'
    forward_cmd = 'ovs-ofctl add-flow s1 "in_port=1,actions=output:3"'

    s1.cmd(drop_cmd)
    s1.cmd(forward_cmd)

    info(">>> Flows installed, running AFTER pings\n")

    # AFTER installing flows
    with open("result2.txt", "a") as f:
        f.write("\n=== After installing flows ===\n\n")
        f.write("Ping h1 -> h3:\n")
        f.write(h1.cmd(f"ping -c 1 -w 1 {dest_ip}") + "\n")
        f.write("Ping h2 -> h3:\n")
        f.write(h2.cmd(f"ping -c 1 -w 1 {dest_ip}") + "\n")

        # Record commands
        f.write("\nCommands used:\n")
        f.write(drop_cmd + "\n")
        f.write(forward_cmd + "\n")

    info(">>> ALL DONE. Stopping network.\n")
    net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    run()

