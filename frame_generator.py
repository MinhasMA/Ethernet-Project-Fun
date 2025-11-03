#!/usr/bin/env python3
"""
Interactive Frame Generator for 100GBASE-R Frames

Generates valid 100GBASE-R frames with VLAN and PFC support.
Supports interactive configuration and can save to pcap or send directly.
"""

import argparse
import sys
from scapy.all import wrpcap
from ethernet_utils import (
    create_base_frame,
    add_vlan_tag,
    create_pfc_frame,
    create_vlan_pfc_frame,
    create_jumbo_frame,
    get_frame_info,
    validate_frame_size,
    VLANConfig
)


def generate_frames(args):
    """Generate frames based on command-line arguments."""
    frames = []
    
    # Parse MAC addresses
    src_mac = args.src_mac
    dst_mac = args.dst_mac
    
    # Generate specified number of frames
    for i in range(args.count):
        frame = None
        
        # Determine frame type
        if args.pfc:
            # Generate PFC frame
            priority_vector = args.pfc_priority_vector if args.pfc_priority_vector else 0xFF
            pause_times = args.pfc_pause_times if args.pfc_pause_times else [65535] * 8
            
            if args.vlan_id:
                vlan_config = VLANConfig(
                    vlan_id=args.vlan_id,
                    priority=args.vlan_priority
                )
                frame = create_vlan_pfc_frame(
                    src_mac, dst_mac, vlan_config,
                    priority_vector, pause_times
                )
            else:
                frame = create_pfc_frame(src_mac, dst_mac, priority_vector, pause_times)
        
        elif args.jumbo:
            # Generate jumbo frame
            payload_size = args.jumbo_size if args.jumbo_size else 9000
            vlan_config = None
            
            if args.vlan_id:
                vlan_config = VLANConfig(
                    vlan_id=args.vlan_id,
                    priority=args.vlan_priority
                )
            
            frame = create_jumbo_frame(src_mac, dst_mac, payload_size, vlan_config)
        
        else:
            # Generate standard frame
            payload = args.payload if args.payload else b"Hello, 100GBASE-R!"
            
            # Adjust payload size if specified
            if args.payload_size:
                if args.payload:
                    payload = args.payload[:args.payload_size]
                    payload = payload.ljust(args.payload_size, b'\x00')
                else:
                    payload = b"X" * args.payload_size
            
            frame = create_base_frame(src_mac, dst_mac, payload)
            
            # Add VLAN tag if specified
            if args.vlan_id:
                vlan_config = VLANConfig(
                    vlan_id=args.vlan_id,
                    priority=args.vlan_priority
                )
                frame = add_vlan_tag(frame, vlan_config)
        
        frames.append(frame)
        
        # Show preview of first frame
        if i == 0 and args.verbose:
            info = get_frame_info(frame)
            print(f"\nFrame Preview:")
            print(f"  Size: {info['size']} bytes")
            print(f"  Source MAC: {info['src_mac']}")
            print(f"  Destination MAC: {info['dst_mac']}")
            print(f"  VLAN: {'Yes' if info['has_vlan'] else 'No'}")
            if info['has_vlan']:
                print(f"    VLAN ID: {info['vlan_id']}")
                print(f"    Priority: {info['vlan_priority']}")
            print(f"  EtherType: {info['ethertype']}")
            
            # Validate frame
            is_valid, actual_size, min_size, max_size = validate_frame_size(frame)
            print(f"  Valid: {'Yes' if is_valid else 'No'}")
            if not is_valid:
                print(f"    Warning: Frame size {actual_size} not in range [{min_size}, {max_size}]")
    
    return frames


def main():
    parser = argparse.ArgumentParser(
        description="Generate 100GBASE-R frames with VLAN and PFC support",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate a simple VLAN-tagged frame
  %(prog)s --vlan-id 100 --vlan-priority 5 -c 10 -o output.pcap
  
  # Generate PFC frames
  %(prog)s --pfc --pfc-priority-vector 0xFF --pfc-pause-times 65535 65535 0 0 0 0 0 0
  
  # Generate jumbo frames
  %(prog)s --jumbo --jumbo-size 9000 --vlan-id 200
        """
    )
    
    # MAC addresses
    parser.add_argument("--src-mac", "-s", default="00:11:22:33:44:55",
                       help="Source MAC address (default: 00:11:22:33:44:55)")
    parser.add_argument("--dst-mac", "-d", default="FF:FF:FF:FF:FF:FF",
                       help="Destination MAC address (default: FF:FF:FF:FF:FF:FF)")
    
    # VLAN options
    parser.add_argument("--vlan-id", type=int, metavar="ID",
                       help="VLAN ID (1-4095)")
    parser.add_argument("--vlan-priority", type=int, default=0, metavar="PRIORITY",
                       help="VLAN priority/CoS (0-7, default: 0)")
    
    # Frame type options
    parser.add_argument("--pfc", action="store_true",
                       help="Generate PFC (Priority Flow Control) frames")
    parser.add_argument("--pfc-priority-vector", type=int, metavar="VECTOR",
                       help="PFC priority enable vector (8-bit, default: 0xFF)")
    parser.add_argument("--pfc-pause-times", type=int, nargs=8, metavar=("P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7"),
                       help="PFC pause times for each priority (8 values, each 0-65535)")
    
    parser.add_argument("--jumbo", action="store_true",
                       help="Generate jumbo frames")
    parser.add_argument("--jumbo-size", type=int, metavar="SIZE",
                       help="Jumbo frame payload size in bytes (default: 9000)")
    
    # Payload options
    parser.add_argument("--payload", type=bytes, metavar="BYTES",
                       help="Custom payload (bytes)")
    parser.add_argument("--payload-size", type=int, metavar="SIZE",
                       help="Payload size in bytes")
    
    # Output options
    parser.add_argument("--count", "-c", type=int, default=1, metavar="N",
                       help="Number of frames to generate (default: 1)")
    parser.add_argument("--output", "-o", metavar="FILE",
                       help="Output pcap file (if not specified, frames are printed)")
    parser.add_argument("--send", action="store_true",
                       help="Send frames directly (requires interface)")
    parser.add_argument("--interface", "-i", metavar="IFACE",
                       help="Network interface for sending (required with --send)")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Show detailed frame information")
    
    args = parser.parse_args()
    
    # Validation
    if args.vlan_id is not None:
        if args.vlan_id < 0 or args.vlan_id > 4095:
            parser.error("VLAN ID must be between 0 and 4095")
    
    if args.vlan_priority < 0 or args.vlan_priority > 7:
        parser.error("VLAN priority must be between 0 and 7")
    
    if args.send and not args.interface:
        parser.error("--interface is required when using --send")
    
    # Generate frames
    try:
        frames = generate_frames(args)
        
        if args.verbose:
            print(f"\nGenerated {len(frames)} frame(s)")
        
        # Output frames
        if args.output:
            wrpcap(args.output, frames)
            print(f"Saved {len(frames)} frame(s) to {args.output}")
        
        if args.send:
            from scapy.all import sendp
            print(f"Sending {len(frames)} frame(s) on interface {args.interface}...")
            for frame in frames:
                sendp(frame, iface=args.interface, verbose=0)
            print("Frames sent")
        
        if not args.output and not args.send:
            # Print frame summary
            print(f"Generated {len(frames)} frame(s)")
            if args.verbose:
                for i, frame in enumerate(frames[:5]):  # Show first 5
                    info = get_frame_info(frame)
                    print(f"Frame {i+1}: {info['size']} bytes, "
                          f"{info['src_mac']} -> {info['dst_mac']}")
                if len(frames) > 5:
                    print(f"... and {len(frames) - 5} more")
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

