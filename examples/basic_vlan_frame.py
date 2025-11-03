#!/usr/bin/env python3
"""
Basic VLAN Frame Generation Example

Demonstrates how to create and work with VLAN-tagged Ethernet frames.
"""

from ethernet_utils import create_base_frame, add_vlan_tag, VLANConfig, get_frame_info
from scapy.all import wrpcap

def main():
    print("Basic VLAN Frame Generation Example")
    print("=" * 40)
    
    # Define MAC addresses
    src_mac = "00:11:22:33:44:55"
    dst_mac = "AA:BB:CC:DD:EE:FF"
    
    # Create base frame
    print("\n1. Creating base Ethernet frame...")
    payload = b"This is a test payload for VLAN frame"
    base_frame = create_base_frame(src_mac, dst_mac, payload)
    print(f"   Base frame created: {len(bytes(base_frame))} bytes")
    
    # Add VLAN tag
    print("\n2. Adding VLAN tag (VLAN ID 100, Priority 5)...")
    vlan_config = VLANConfig(vlan_id=100, priority=5)
    vlan_frame = add_vlan_tag(base_frame, vlan_config)
    print(f"   VLAN frame created: {len(bytes(vlan_frame))} bytes")
    
    # Get frame information
    print("\n3. Frame Information:")
    info = get_frame_info(vlan_frame)
    print(f"   Size: {info['size']} bytes")
    print(f"   Source MAC: {info['src_mac']}")
    print(f"   Destination MAC: {info['dst_mac']}")
    print(f"   Has VLAN: {info['has_vlan']}")
    print(f"   VLAN ID: {info.get('vlan_id', 'N/A')}")
    print(f"   VLAN Priority: {info.get('vlan_priority', 'N/A')}")
    
    # Save to pcap file
    output_file = "example_vlan_frame.pcap"
    wrpcap(output_file, vlan_frame)
    print(f"\n4. Frame saved to {output_file}")
    
    # Generate multiple frames with different VLAN IDs
    print("\n5. Generating multiple frames with different VLANs...")
    frames = []
    for vlan_id in [100, 200, 300]:
        vlan_config = VLANConfig(vlan_id=vlan_id, priority=0)
        frame = add_vlan_tag(base_frame, vlan_config)
        frames.append(frame)
        print(f"   Created frame with VLAN ID {vlan_id}")
    
    output_file_multi = "example_multiple_vlan_frames.pcap"
    wrpcap(output_file_multi, frames)
    print(f"   Saved {len(frames)} frames to {output_file_multi}")

if __name__ == "__main__":
    main()

