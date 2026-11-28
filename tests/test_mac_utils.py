import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import mac_utils as m  # noqa: E402

NETSH_CONNECTED = """
There is 1 interface on the system:

    Name                   : Wi-Fi
    Description            : Intel(R) Wi-Fi 6 AX201 160MHz
    GUID                   : 5a1f3c0e-0000-0000-0000-000000000000
    Physical address       : 11:22:33:44:55:66
    State                  : connected
    SSID                   : OfficeNet
    BSSID                  : a4:2b:b0:c3:d1:e7
    Network type           : Infrastructure
    Radio type             : 802.11ax
    Channel                : 36
"""

NETSH_WIN11_AP = """
    Name                   : Wi-Fi
    State                  : connected
    SSID                   : HomeNet
    AP BSSID               : 5C-A6-E6-12-34-56
    Band                   : 5 GHz
"""

NETSH_DISCONNECTED = """
    Name                   : Wi-Fi
    Physical address       : 11:22:33:44:55:66
    State                  : disconnected
"""

ROUTE = """
IPv4 Route Table
Active Routes:
Network Destination        Netmask          Gateway       Interface  Metric
          0.0.0.0          0.0.0.0      192.168.1.1   192.168.1.23     35
          0.0.0.0          0.0.0.0      10.0.0.1      10.0.0.5         600
        127.0.0.0        255.0.0.0         On-link         127.0.0.1    331
"""

ARP = """
Interface: 192.168.1.23 --- 0x9
  Internet Address      Physical Address      Type
  192.168.1.1           a4-2b-b0-c3-d1-e7     dynamic
  192.168.1.255         ff-ff-ff-ff-ff-ff     static
"""


class TestNormalize(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(m.normalize_mac("a4-2b-b0-c3-d1-e7"), "A4:2B:B0:C3:D1:E7")
        self.assertEqual(m.normalize_mac("A42BB0C3D1E7"), "A4:2B:B0:C3:D1:E7")

    def test_rejects(self):
        for bad in ("", None, "00:00:00:00:00:00", "ff:ff:ff:ff:ff:ff", "12:34"):
            self.assertIsNone(m.normalize_mac(bad))


class TestParsers(unittest.TestCase):
    def test_bssid(self):
        self.assertEqual(m.parse_wlan_bssid(NETSH_CONNECTED), "A4:2B:B0:C3:D1:E7")

    def test_bssid_not_adapter_mac(self):
        self.assertNotEqual(m.parse_wlan_bssid(NETSH_CONNECTED), "11:22:33:44:55:66")

    def test_ap_bssid(self):
        self.assertEqual(m.parse_wlan_bssid(NETSH_WIN11_AP), "5C:A6:E6:12:34:56")

    def test_disconnected(self):
        self.assertIsNone(m.parse_wlan_bssid(NETSH_DISCONNECTED))

    def test_gateway_lowest_metric(self):
        self.assertEqual(m.parse_default_gateway(ROUTE), "192.168.1.1")

    def test_arp(self):
        self.assertEqual(m.parse_arp_mac(ARP, "192.168.1.1"), "A4:2B:B0:C3:D1:E7")
        self.assertIsNone(m.parse_arp_mac(ARP, "192.168.1.99"))


class TestFetch(unittest.TestCase):
    def test_result_has_no_ip(self):
        orig = m._run
        m_sys = m.sys.platform
        try:
            m.sys.platform = "win32"
            m._run = lambda cmd, timeout=15: NETSH_CONNECTED if cmd[0] == "netsh" else ""
            res = m.fetch_router_mac()
            self.assertEqual((res.mac, res.source), ("A4:2B:B0:C3:D1:E7", "wifi"))
        finally:
            m._run, m.sys.platform = orig, m_sys

    def test_gateway_fallback(self):
        orig = m._run
        m_sys = m.sys.platform

        def fake(cmd, timeout=15):
            return {"netsh": NETSH_DISCONNECTED, "route": ROUTE, "arp": ARP}.get(cmd[0], "")

        try:
            m.sys.platform = "win32"
            m._run = fake
            res = m.fetch_router_mac()
            self.assertEqual((res.mac, res.source), ("A4:2B:B0:C3:D1:E7", "gateway"))
        finally:
            m._run, m.sys.platform = orig, m_sys

    def test_error_when_nothing(self):
        orig = m._run
        m_sys = m.sys.platform
        try:
            m.sys.platform = "win32"
            m._run = lambda cmd, timeout=15: ""
            with self.assertRaises(m.MacFetchError):
                m.fetch_router_mac()
        finally:
            m._run, m.sys.platform = orig, m_sys


if __name__ == "__main__":
    unittest.main()
