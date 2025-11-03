#!/usr/bin/env python3
"""
PFC Frame Generation Example

Demonstrates how to create Priority Flow Control (PFC) frames
according to IEEE 802.1Qbb.
"""

from ethernet_utils import create_pfc_frame, create_vlan_pfc_frame, VLANConfig, get_frame_info
from scapy.all import wrpcap

def main():
    print("PFC Frame Generation Example")
    print("=" * 40)
    
    # Define MAC addresses
    src_mac = "00:11:22:33:44:55"
    dst_mac = "01:80:C2:00:00:01"  # Link-local multicast for PFC
    
    # Create basic PFC frame
    print("\n1. Creating basic PFC frame...")
    print("   Enabling priorities 0, 1, 2, 3")
    priority_enable = 0x0F  # Enable priorities 0-3 (bits 0-3 set)
    pause_times = [65535, 65535, 65535, 65535, 0, 0, 0, 0]  # Pause quanta for each priority
    
    pfc_frame = create_pfc_frame(src_mac, dst_mac, priority_enable, pause_times)
    print(f"   PFC frame created: {len(bytes(pfc_frame))} bytes")
    
    # Get frame information
    info = get_frame_info(pfc_frame)
    print("\n2. PFC Frame Information:")
    print(f"   Size: {info['size']} bytes")
    print(f"   Source MAC: {info['src_mac']}")
    print(f"   Destination MAC: {info['dst_mac']}")
    print(f"   EtherType: {info['ethertype']} (0x8808 = 802.3x Flow Control)")
    
    # Save to pcap file
    output_file = "example_pfc_frame.pcap"
    wrpcap(output_file, pfc_frame)
    print(f"\n3. PFC frame saved to {output_file}")
    
    # Create PFC frame with VLAN tag
    print("\n4. Creating VLAN-tagged PFC frame...")
    vlan_config = VLANConfig(vlan_id=100, priority=6)
    vlan_pfc_frame = create_vlan_pfc_frame(
        src_mac, dst_mac, vlan_config, priority_enable, pause_times
    )
    print(f"   VLAN-tagged PFC frame created: {len(bytes(vlan_pfc_frame))} bytes")
    
    info_vlan = get_frame_info(vlan_pfc_frame)
    print("\n5. VLAN-tagged PFC Frame Information:")
    print(f"   Size: {info_vlan['size']} bytes")
    print(f"   Has VLAN: {info_vlan['has_vlan']}")
    if info_vlan['has_vlan']:
        print(f"   VLAN ID: {info_vlan['vlan_id']}")
        print(f"   VLAN Priority: {info_vlan['vlan_priority']}")
    
    output_file_vlan = "example_vlan_pfc_frame.pcap"
    wrpcap(output_file_vlan, vlan_pfc_frame)
    print(f"\n6. VLAN-tagged PFC frame saved to {output_file_vlan}")
    
    # Generate different PFC pause scenarios
    print("\n7. Generating different PFC pause scenarios...")
    scenarios = [
        ("All priorities paused", 0xFF, [65535] * 8),
        ("Only priority 0 paused", 0x01, [65535, 0, 0, 0, 0, 0, 0, 0]),
        ("Priorities 4-7 paused", 0xF0, [0, 0, 0, 0, 65535, 65535, 65535, 65535]),
    ]
    
    frames = []
    for desc, prio_enable, pause_times in scenarios:
        frame = create_pfc_frame(src_mac, dst_mac, prio_enable, pause_times)
        frames.append(frame)
        print(f"   Created: {desc}")
    
    output_file_multi = "example_multiple_pfc_frames.pcap"
    wrpcap(output_file_multi, frames)
    print(f"   Saved {len(frames)} PFC frames to {output_file_multi}")

if __name__ == "__main__":
    main()

