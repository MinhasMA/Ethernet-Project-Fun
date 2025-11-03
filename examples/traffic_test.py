#!/usr/bin/env python3
"""
Traffic Generation Test Example

Demonstrates different traffic generation patterns for testing
100GBASE-R interfaces.
"""

import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ethernet_utils import create_base_frame, create_jumbo_frame, add_vlan_tag, VLANConfig
from scapy.all import sendp, get_if_list

def test_simple_traffic(interface, count=10):
    """Send simple Ethernet frames"""
    print(f"\n1. Sending {count} simple Ethernet frames...")
    src_mac = "00:11:22:33:44:55"
    dst_mac = "FF:FF:FF:FF:FF:FF"
    
    packet = create_base_frame(src_mac, dst_mac, b"Simple test packet" * 80)
    
    for i in range(count):
        sendp(packet, iface=interface, verbose=0)
        if (i + 1) % 10 == 0:
            print(f"   Sent {i + 1} packets...")
    
    print(f"   Completed: {count} packets sent")

def test_vlan_traffic(interface, count=10):
    """Send VLAN-tagged frames"""
    print(f"\n2. Sending {count} VLAN-tagged frames...")
    src_mac = "00:11:22:33:44:55"
    dst_mac = "AA:BB:CC:DD:EE:FF"
    
    base_packet = create_base_frame(src_mac, dst_mac, b"VLAN test packet" * 80)
    
    vlan_ids = [100, 200, 300]
    packets = []
    for vlan_id in vlan_ids:
        vlan_config = VLANConfig(vlan_id=vlan_id, priority=0)
        packet = add_vlan_tag(base_packet, vlan_config)
        packets.append(packet)
    
    for i in range(count):
        packet = packets[i % len(packets)]
        sendp(packet, iface=interface, verbose=0)
        if (i + 1) % 10 == 0:
            print(f"   Sent {i + 1} packets...")
    
    print(f"   Completed: {count} packets sent (VLANs: {vlan_ids})")

def test_jumbo_traffic(interface, count=5):
    """Send jumbo frames"""
    print(f"\n3. Sending {count} jumbo frames...")
    src_mac = "00:11:22:33:44:55"
    dst_mac = "AA:BB:CC:DD:EE:FF"
    
    # Create 9000 byte jumbo frame
    packet = create_jumbo_frame(src_mac, dst_mac, 9000)
    
    for i in range(count):
        sendp(packet, iface=interface, verbose=0)
        print(f"   Sent jumbo frame {i + 1}/{count} ({len(bytes(packet))} bytes)...")
    
    print(f"   Completed: {count} jumbo frames sent")

def test_mixed_size_traffic(interface, count=20):
    """Send frames of different sizes"""
    print(f"\n4. Sending {count} frames of mixed sizes...")
    src_mac = "00:11:22:33:44:55"
    dst_mac = "AA:BB:CC:DD:EE:FF"
    
    sizes = [64, 256, 512, 1024, 1500]
    packets = []
    
    for size in sizes:
        payload_size = max(0, size - 18)  # Subtract Ethernet header
        packet = create_base_frame(src_mac, dst_mac, b"X" * payload_size)
        packets.append(packet)
    
    print(f"   Frame sizes: {sizes} bytes")
    for i in range(count):
        packet = packets[i % len(packets)]
        sendp(packet, iface=interface, verbose=0)
        if (i + 1) % 5 == 0:
            print(f"   Sent {i + 1} packets...")
    
    print(f"   Completed: {count} packets sent")

def main():
    print("Traffic Generation Test Example")
    print("=" * 50)
    
    # List available interfaces
    interfaces = get_if_list()
    print("\nAvailable interfaces:")
    for i, iface in enumerate(interfaces, 1):
        print(f"  {i}. {iface}")
    
    # Get interface from user or use first available
    if len(interfaces) == 0:
        print("\nError: No network interfaces found!")
        sys.exit(1)
    
    # For demo purposes, use the first interface
    # In production, you should specify the interface
    interface = interfaces[0]
    print(f"\nUsing interface: {interface}")
    print("(Note: This is a demo. Modify the script to use your target interface)")
    
    # Check if running as demo (no actual sending)
    demo_mode = True
    if len(sys.argv) > 1 and sys.argv[1] == "--send":
        demo_mode = False
    
    if demo_mode:
        print("\nDEMO MODE: Not sending actual packets")
        print("Run with --send argument to actually send packets")
        print("\nTest scenarios that would run:")
        print("  - Simple Ethernet frames")
        print("  - VLAN-tagged frames")
        print("  - Jumbo frames")
        print("  - Mixed size frames")
    else:
        print("\nSending actual traffic...")
        try:
            test_simple_traffic(interface, count=10)
            test_vlan_traffic(interface, count=10)
            test_jumbo_traffic(interface, count=5)
            test_mixed_size_traffic(interface, count=20)
            print("\n" + "=" * 50)
            print("All tests completed!")
        except KeyboardInterrupt:
            print("\n\nInterrupted by user")
        except Exception as e:
            print(f"\nError: {e}")

if __name__ == "__main__":
    main()

