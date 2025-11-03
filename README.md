# 100GBASE-R Frame Generation and Traffic Pushing

A Python/Scapy-based toolkit for generating valid 100GBASE-R Ethernet frames with VLAN tagging and Priority Flow Control (PFC) support. Designed for high-performance line-rate traffic generation on 100 Gbps bare-metal interfaces.

## Features

- **100GBASE-R Frame Generation**: Create standard and jumbo frames (up to 9216 bytes)
- **VLAN Tagging**: Full support for IEEE 802.1Q VLAN tags with configurable priority/CoS
- **Priority Flow Control (PFC)**: Generate IEEE 802.1Qbb PFC frames for flow control
- **High-Performance Traffic Generation**: Push line-rate traffic using Scapy's optimized sendp()
- **Multiple Traffic Patterns**: CBR, burst mode, and line-rate saturation
- **Interactive CLI**: Easy-to-use command-line tools with extensive configuration options

## Requirements

- Python 3.8 or higher
- Scapy 3.0.0 or higher
- Root/administrator privileges (for raw socket access on most systems)
- A network interface capable of handling 100 Gbps traffic (for traffic generation)

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd "Ethernet Project Fun"
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Install Scapy with additional performance optimizations:
```bash
pip install scapy[complete]
```

## Quick Start

### Generate a VLAN-tagged frame:

```bash
python frame_generator.py --vlan-id 100 --vlan-priority 5 -c 10 -o output.pcap
```

### Send line-rate traffic:

```bash
sudo python traffic_sender.py -i eth0 --line-rate --duration 10
```

### Generate PFC frames:

```bash
python frame_generator.py --pfc --pfc-priority-vector 0xFF --pfc-pause-times 65535 65535 0 0 0 0 0 0 -o pfc_frames.pcap
```

## Project Structure

```
.
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── ethernet_utils.py         # Core frame construction utilities
├── frame_generator.py        # Interactive frame generation script
├── traffic_sender.py         # High-performance traffic sender
├── examples/                 # Example scripts
│   ├── basic_vlan_frame.py  # Basic VLAN frame example
│   ├── pfc_frame_example.py # PFC frame example
│   └── traffic_test.py      # Traffic generation example
└── docs/
    └── USAGE.md             # Detailed usage documentation
```

## Usage

### Frame Generator (`frame_generator.py`)

Generate Ethernet frames with various options:

```bash
# Basic frame
python frame_generator.py --src-mac 00:11:22:33:44:55 --dst-mac FF:FF:FF:FF:FF:FF

# VLAN-tagged frame
python frame_generator.py --vlan-id 100 --vlan-priority 5 -c 100 -o vlan_frames.pcap

# PFC frame
python frame_generator.py --pfc --pfc-priority-vector 0x0F --pfc-pause-times 65535 65535 0 0 0 0 0 0

# Jumbo frame
python frame_generator.py --jumbo --jumbo-size 9000 --vlan-id 200

# Send directly (requires interface)
sudo python frame_generator.py --vlan-id 100 --send -i eth0 -c 1000
```

### Traffic Sender (`traffic_sender.py`)

Send high-performance traffic:

```bash
# Line-rate traffic for 10 seconds
sudo python traffic_sender.py -i eth0 --line-rate --duration 10

# Constant bit rate (1M pps)
sudo python traffic_sender.py -i eth0 --cbr --rate 1000000 --count 100000

# Burst mode
sudo python traffic_sender.py -i eth0 --burst --burst-size 1000 --burst-interval 0.1

# Mixed traffic pattern with VLAN
sudo python traffic_sender.py -i eth0 --line-rate --pattern mixed --vlan-id 100 --duration 5
```

### Examples

Run the example scripts to see various use cases:

```bash
# Basic VLAN frame generation
python examples/basic_vlan_frame.py

# PFC frame generation
python examples/pfc_frame_example.py

# Traffic generation test (demo mode)
python examples/traffic_test.py

# Traffic generation test (actual sending)
sudo python examples/traffic_test.py --send
```

## Packet.net Deployment

This project has been tested on Packet.net 100 Gbps bare-metal servers. For optimal performance:

1. **Interface Selection**: Use the high-speed interface (typically `eth0` or `ens3f0`)
2. **CPU Affinity**: Bind sending threads to specific CPU cores for better performance
3. **MTU**: Ensure jumbo frames are supported: `sudo ip link set dev eth0 mtu 9000`
4. **Ring Buffers**: Increase ring buffer sizes:
   ```bash
   sudo ethtool -G eth0 rx 4096 tx 4096
   ```
5. **RSS Queues**: Enable Receive Side Scaling for multi-queue interfaces
6. **Firewall**: Disable firewall rules that might interfere: `sudo iptables -F`

Example Packet.net deployment:

```bash
# On Packet.net server
sudo ip link set dev eth0 mtu 9000
sudo ethtool -G eth0 rx 4096 tx 4096

# Run traffic generation
sudo python traffic_sender.py -i eth0 --line-rate --pattern jumbo --duration 60 --verbose
```

## Frame Formats

### Standard Ethernet Frame
- Minimum size: 64 bytes
- Maximum size: 9216 bytes (jumbo frames)
- Supports VLAN tagging (IEEE 802.1Q)

### PFC Frame (IEEE 802.1Qbb)
- EtherType: 0x8808 (802.3x Flow Control)
- Opcode: 0x0101 (PFC)
- 8 priority classes with individual pause times
- Minimum frame size: 64 bytes

## Performance Notes

- **Line Rate**: For true line-rate performance, consider using DPDK or specialized hardware
- **Scapy Limitations**: Scapy is optimized but may not achieve full 100 Gbps on all hardware
- **Packet Rates**: Typical Scapy performance: 100K-1M pps depending on packet size and hardware
- **Multi-threading**: The traffic sender supports multi-threaded operation for better performance

## Troubleshooting

**"Permission denied" errors:**
- Run with `sudo` (requires root privileges for raw sockets)

**Interface not found:**
- List available interfaces: `ip link show` or `ifconfig`
- Use the correct interface name (e.g., `eth0`, `ens3f0`, `eno1`)

**Low performance:**
- Check CPU affinity and CPU usage
- Increase ring buffer sizes
- Disable firewall/iptables rules
- Use jumbo frames for better throughput
- Consider using DPDK for maximum performance

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

## License

This project is provided as-is for educational and testing purposes.

## Acknowledgments

- Built with [Scapy](https://scapy.net/)
- IEEE 802.1Qbb (Priority Flow Control) support
- Tested on Packet.net 100 Gbps bare-metal infrastructure

