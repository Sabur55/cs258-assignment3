#!/usr/bin/env python3

from mininet.topo import Topo
from mininet.net import Mininet
from mininet.node import Node
from mininet.log import setLogLevel, info


# simple router class with ip forwarding
class LinuxRouter(Node):
    def config(self, **params):
        super().config(**params)
        self.cmd("sysctl -w net.ipv4.ip_forward=1")

    def terminate(self):
        self.cmd("sysctl -w net.ipv4.ip_forward=0")
        super().terminate()


class Exp1Topo(Topo):
    def build(self):

        r1 = self.addNode('r1', cls=LinuxRouter)
        r2 = self.addNode('r2', cls=LinuxRouter)

        h1 = self.addHost('h1')  # ip set later
        h2 = self.addHost('h2')
        h3 = self.addHost('h3')

        # h1 to r1
        self.addLink(h1, r1, intfName2="r1-eth0")

        # h2 to r1
        self.addLink(h2, r1, intfName2="r1-eth2")

        # r1 to r2
        self.addLink(r1, r2,
            intfName1="r1-eth1",
            intfName2="r2-eth0")

        # r2 to h3
        self.addLink(r2, h3, intfName1="r2-eth1")


def run():
    topo = Exp1Topo()
    net = Mininet(topo=topo, controller=None, autoSetMacs=True)
    net.start()

    h1 = net.get('h1')
    h2 = net.get('h2')
    h3 = net.get('h3')
    r1 = net.get('r1')
    r2 = net.get('r2')

    # set host IPs
    h1.setIP("10.0.0.1/24", intf="h1-eth0")
    h2.setIP("10.0.0.2/24", intf="h2-eth0")
    h3.setIP("10.0.2.2/24", intf="h3-eth0")

    # set router IPs
    r1.setIP("10.0.0.3/24", intf="r1-eth0")
    r1.setIP("10.0.1.1/24", intf="r1-eth1")
    r1.setIP("10.0.0.4/24", intf="r1-eth2")

    r2.setIP("10.0.1.2/24", intf="r2-eth0")
    r2.setIP("10.0.2.1/24", intf="r2-eth1")

    # default gateways on hosts
    h1.cmd("ip route add default via 10.0.0.3 dev h1-eth0")
    h2.cmd("ip route add default via 10.0.0.4 dev h2-eth0")
    h3.cmd("ip route add default via 10.0.2.1 dev h3-eth0")

    # router routes
    r1.cmd("ip route add 10.0.2.0/24 via 10.0.1.2 dev r1-eth1")
    r2.cmd("ip route add 10.0.0.0/24 via 10.0.1.1 dev r2-eth0")

    # direct host routes (r1 has two interfaces in 10.0.0.x)
    r1.cmd("ip route add 10.0.0.1/32 dev r1-eth0")
    r1.cmd("ip route add 10.0.0.2/32 dev r1-eth2")

    # pings
    with open("result1.txt", "w") as f:
        f.write("Ping h1 -> h3\n")
        f.write(h1.cmd("ping -c 1 10.0.2.2") + "\n")

        f.write("Ping h2 -> h3\n")
        f.write(h2.cmd("ping -c 1 10.0.2.2") + "\n")

        f.write("Ping h3 -> h1\n")
        f.write(h3.cmd("ping -c 1 10.0.0.1") + "\n")

        f.write("Ping h3 -> h2\n")
        f.write(h3.cmd("ping -c 1 10.0.0.2") + "\n")

    net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    run()





