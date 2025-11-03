#!/usr/bin/env python3
"""
High-Performance Traffic Sender for 100GBASE-R Interfaces

Pushes line-rate traffic using Scapy's sendp() function.
Supports CBR, burst mode, and line-rate saturation.
"""

import argparse
import sys
import time
import threading
from scapy.all import sendp, get_if_list
from ethernet_utils import (
    create_base_frame,
    add_vlan_tag,
    create_pfc_frame,
    create_jumbo_frame,
    VLANConfig
)


class TrafficSender:
    """High-performance traffic sender with statistics tracking"""
    
    def __init__(self, interface, verbose=False):
        self.interface = interface
        self.verbose = verbose
        self.packets_sent = 0
        self.bytes_sent = 0
        self.start_time = None
        self.stop_event = threading.Event()
        self.lock = threading.Lock()
    
    def update_stats(self, packet):
        """Update statistics (thread-safe)"""
        with self.lock:
            self.packets_sent += 1
            self.bytes_sent += len(bytes(packet))
    
    def send_packets(self, packets, count=None, rate=None, loop=False):
        """
        Send packets with optional rate limiting.
        
        Args:
            packets: List of packets or single packet
            count: Number of packets to send (None for infinite)
            rate: Packets per second (None for maximum rate)
            loop: Whether to loop through packets
        """
        if not isinstance(packets, list):
            packets = [packets]
        
        self.start_time = time.time()
        self.packets_sent = 0
        self.bytes_sent = 0
        
        packet_iter = 0
        
        try:
            while not self.stop_event.is_set():
                if count is not None and self.packets_sent >= count:
                    break
                
                # Get next packet
                if loop:
                    packet = packets[packet_iter % len(packets)]
                    packet_iter += 1
                else:
                    if packet_iter < len(packets):
                        packet = packets[packet_iter]
                        packet_iter += 1
                    else:
                        break
                
                # Send packet
                sendp(packet, iface=self.interface, verbose=0)
                self.update_stats(packet)
                
                # Rate limiting
                if rate is not None:
                    time.sleep(1.0 / rate)
        
        except KeyboardInterrupt:
            if self.verbose:
                print("\nInterrupted by user")
    
    def send_burst(self, packets, burst_size, burst_interval):
        """
        Send packets in bursts.
        
        Args:
            packets: List of packets
            burst_size: Number of packets per burst
            burst_interval: Time between bursts (seconds)
        """
        self.start_time = time.time()
        self.packets_sent = 0
        self.bytes_sent = 0
        
        packet_iter = 0
        
        try:
            while not self.stop_event.is_set():
                # Send burst
                for _ in range(burst_size):
                    if packet_iter >= len(packets):
                        packet_iter = 0
                    
                    packet = packets[packet_iter % len(packets)]
                    sendp(packet, iface=self.interface, verbose=0)
                    self.update_stats(packet)
                    packet_iter += 1
                
                # Wait for next burst
                time.sleep(burst_interval)
        
        except KeyboardInterrupt:
            if self.verbose:
                print("\nInterrupted by user")
    
    def send_line_rate(self, packet, duration=None):
        """
        Send packets at maximum line rate.
        
        Args:
            packet: Packet to send
            duration: Duration in seconds (None for infinite)
        """
        self.start_time = time.time()
        self.packets_sent = 0
        self.bytes_sent = 0
        
        try:
            while not self.stop_event.is_set():
                if duration is not None:
                    if time.time() - self.start_time >= duration:
                        break
                
                sendp(packet, iface=self.interface, verbose=0)
                self.update_stats(packet)
        
        except KeyboardInterrupt:
            if self.verbose:
                print("\nInterrupted by user")
    
    def get_stats(self):
        """Get current statistics"""
        elapsed = time.time() - self.start_time if self.start_time else 0
        
        if elapsed > 0:
            pps = self.packets_sent / elapsed
            bps = self.bytes_sent * 8 / elapsed
            gbps = bps / 1e9
        else:
            pps = bps = gbps = 0
        
        return {
            "packets": self.packets_sent,
            "bytes": self.bytes_sent,
            "elapsed": elapsed,
            "pps": pps,
            "bps": bps,
            "gbps": gbps
        }
    
    def print_stats(self):
        """Print current statistics"""
        stats = self.get_stats()
        print(f"\nStatistics:")
        print(f"  Packets sent: {stats['packets']:,}")
        print(f"  Bytes sent: {stats['bytes']:,}")
        print(f"  Elapsed time: {stats['elapsed']:.2f} seconds")
        print(f"  Rate: {stats['pps']:,.0f} packets/sec")
        print(f"  Bit rate: {stats['gbps']:.2f} Gbps")
    
    def stop(self):
        """Stop sending packets"""
        self.stop_event.set()


def create_traffic_pattern(pattern_type, src_mac, dst_mac, **kwargs):
    """Create traffic pattern based on type"""
    packets = []
    
    if pattern_type == "simple":
        payload_size = kwargs.get("payload_size", 1500)
        packet = create_base_frame(src_mac, dst_mac, b"X" * payload_size)
        if kwargs.get("vlan_id"):
            vlan_config = VLANConfig(
                vlan_id=kwargs["vlan_id"],
                priority=kwargs.get("vlan_priority", 0)
            )
            packet = add_vlan_tag(packet, vlan_config)
        packets = [packet]
    
    elif pattern_type == "vlan":
        vlan_ids = kwargs.get("vlan_ids", [100, 200, 300])
        payload_size = kwargs.get("payload_size", 1500)
        for vlan_id in vlan_ids:
            vlan_config = VLANConfig(vlan_id=vlan_id, priority=0)
            packet = create_base_frame(src_mac, dst_mac, b"X" * payload_size)
            packet = add_vlan_tag(packet, vlan_config)
            packets.append(packet)
    
    elif pattern_type == "mixed":
        # Mix of different frame sizes
        sizes = kwargs.get("sizes", [64, 256, 512, 1024, 1500])
        for size in sizes:
            payload_size = max(0, size - 18)  # Subtract Ethernet header
            packet = create_base_frame(src_mac, dst_mac, b"X" * payload_size)
            if kwargs.get("vlan_id"):
                vlan_config = VLANConfig(
                    vlan_id=kwargs["vlan_id"],
                    priority=kwargs.get("vlan_priority", 0)
                )
                packet = add_vlan_tag(packet, vlan_config)
            packets.append(packet)
    
    elif pattern_type == "jumbo":
        jumbo_size = kwargs.get("jumbo_size", 9000)
        vlan_config = None
        if kwargs.get("vlan_id"):
            vlan_config = VLANConfig(
                vlan_id=kwargs["vlan_id"],
                priority=kwargs.get("vlan_priority", 0)
            )
        packet = create_jumbo_frame(src_mac, dst_mac, jumbo_size, vlan_config)
        packets = [packet]
    
    elif pattern_type == "pfc":
        priority_vector = kwargs.get("pfc_priority_vector", 0xFF)
        pause_times = kwargs.get("pfc_pause_times", [65535] * 8)
        packet = create_pfc_frame(src_mac, dst_mac, priority_vector, pause_times)
        packets = [packet]
    
    return packets


def main():
    parser = argparse.ArgumentParser(
        description="Send high-performance traffic on 100GBASE-R interfaces",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Send at maximum line rate for 10 seconds
  %(prog)s -i eth0 --line-rate --duration 10
  
  # Send CBR traffic
  %(prog)s -i eth0 --cbr --rate 1000000 --count 100000
  
  # Send burst traffic
  %(prog)s -i eth0 --burst --burst-size 1000 --burst-interval 0.1
  
  # Send mixed traffic pattern
  %(prog)s -i eth0 --pattern mixed --sizes 64 256 512 1500 --loop
        """
    )
    
    # Interface
    parser.add_argument("--interface", "-i", required=True, metavar="IFACE",
                       help="Network interface to send on")
    
    # MAC addresses
    parser.add_argument("--src-mac", "-s", default="00:11:22:33:44:55",
                       help="Source MAC address (default: 00:11:22:33:44:55)")
    parser.add_argument("--dst-mac", "-d", default="FF:FF:FF:FF:FF:FF",
                       help="Destination MAC address (default: FF:FF:FF:FF:FF:FF)")
    
    # Traffic mode
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--line-rate", action="store_true",
                           help="Send at maximum line rate")
    mode_group.add_argument("--cbr", action="store_true",
                           help="Send at constant bit rate (requires --rate)")
    mode_group.add_argument("--burst", action="store_true",
                           help="Send in bursts (requires --burst-size and --burst-interval)")
    
    # Traffic parameters
    parser.add_argument("--duration", type=float, metavar="SECONDS",
                       help="Duration to send traffic (for line-rate mode)")
    parser.add_argument("--rate", type=float, metavar="PPS",
                       help="Packets per second (for CBR mode)")
    parser.add_argument("--count", type=int, metavar="N",
                       help="Number of packets to send (for CBR mode)")
    parser.add_argument("--burst-size", type=int, metavar="N",
                       help="Number of packets per burst")
    parser.add_argument("--burst-interval", type=float, metavar="SECONDS",
                       help="Interval between bursts in seconds")
    
    # Traffic pattern
    parser.add_argument("--pattern", default="simple", choices=["simple", "vlan", "mixed", "jumbo", "pfc"],
                       help="Traffic pattern type (default: simple)")
    parser.add_argument("--payload-size", type=int, metavar="SIZE",
                       help="Payload size in bytes (for simple pattern)")
    parser.add_argument("--sizes", type=int, nargs="+", metavar="SIZE",
                       help="Frame sizes for mixed pattern")
    parser.add_argument("--jumbo-size", type=int, default=9000, metavar="SIZE",
                       help="Jumbo frame size (for jumbo pattern, default: 9000)")
    parser.add_argument("--vlan-id", type=int, metavar="ID",
                       help="VLAN ID")
    parser.add_argument("--vlan-ids", type=int, nargs="+", metavar="ID",
                       help="VLAN IDs for vlan pattern")
    parser.add_argument("--vlan-priority", type=int, default=0, metavar="PRIORITY",
                       help="VLAN priority (0-7, default: 0)")
    parser.add_argument("--loop", action="store_true",
                       help="Loop through packet list")
    
    parser.add_argument("--stats-interval", type=float, default=1.0, metavar="SECONDS",
                       help="Statistics print interval (default: 1.0)")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Verbose output")
    
    args = parser.parse_args()
    
    # Validate interface
    ifaces = get_if_list()
    if args.interface not in ifaces:
        print(f"Warning: Interface {args.interface} not found in system interfaces", file=sys.stderr)
        print(f"Available interfaces: {', '.join(ifaces)}", file=sys.stderr)
    
    # Validate arguments based on mode
    if args.cbr and args.rate is None:
        parser.error("--rate is required for CBR mode")
    
    if args.burst:
        if args.burst_size is None or args.burst_interval is None:
            parser.error("--burst-size and --burst-interval are required for burst mode")
    
    # Create traffic pattern
    pattern_kwargs = {
        "payload_size": args.payload_size,
        "vlan_id": args.vlan_id,
        "vlan_priority": args.vlan_priority,
    }
    
    if args.pattern == "vlan":
        pattern_kwargs["vlan_ids"] = args.vlan_ids or [100, 200, 300]
    elif args.pattern == "mixed":
        pattern_kwargs["sizes"] = args.sizes or [64, 256, 512, 1024, 1500]
    elif args.pattern == "jumbo":
        pattern_kwargs["jumbo_size"] = args.jumbo_size
    
    packets = create_traffic_pattern(
        args.pattern,
        args.src_mac,
        args.dst_mac,
        **pattern_kwargs
    )
    
    if args.verbose:
        print(f"Created {len(packets)} packet pattern(s)")
        print(f"Sending on interface: {args.interface}")
    
    # Create sender
    sender = TrafficSender(args.interface, verbose=args.verbose)
    
    # Statistics thread
    def stats_thread():
        while not sender.stop_event.is_set():
            time.sleep(args.stats_interval)
            if args.verbose:
                sender.print_stats()
    
    stats_thread_obj = threading.Thread(target=stats_thread, daemon=True)
    stats_thread_obj.start()
    
    # Send traffic
    try:
        if args.line_rate:
            print(f"Sending at line rate on {args.interface}... (Ctrl+C to stop)")
            sender.send_line_rate(packets[0], duration=args.duration)
        elif args.cbr:
            print(f"Sending CBR traffic at {args.rate} pps on {args.interface}...")
            sender.send_packets(packets, count=args.count, rate=args.rate, loop=args.loop)
        elif args.burst:
            print(f"Sending burst traffic ({args.burst_size} packets every {args.burst_interval}s) on {args.interface}...")
            sender.send_burst(packets, args.burst_size, args.burst_interval)
    
    except KeyboardInterrupt:
        print("\nStopping...")
        sender.stop()
    
    # Final statistics
    sender.print_stats()


if __name__ == "__main__":
    main()

