# Detailed Usage Guide

This document provides detailed usage instructions and examples for the 100GBASE-R frame generation and traffic pushing toolkit.

## Table of Contents

1. [Frame Generator Usage](#frame-generator-usage)
2. [Traffic Sender Usage](#traffic-sender-usage)
3. [API Reference](#api-reference)
4. [Advanced Examples](#advanced-examples)
5. [Performance Tuning](#performance-tuning)

## Frame Generator Usage

### Basic Options

```bash
python frame_generator.py [OPTIONS]
```

### MAC Address Configuration

```bash
# Specify source and destination MAC addresses
python frame_generator.py \
  --src-mac 00:11:22:33:44:55 \
  --dst-mac AA:BB:CC:DD:EE:FF \
  -c 100 -o frames.pcap
```

### VLAN Tagging

```bash
# Basic VLAN tag
python frame_generator.py --vlan-id 100 -c 10 -o vlan.pcap

# VLAN with priority (CoS)
python frame_generator.py \
  --vlan-id 200 \
  --vlan-priority 6 \
  -c 100 -o vlan_priority.pcap

# Multiple frames with different VLANs
for vlan in 100 200 300; do
  python frame_generator.py \
    --vlan-id $vlan \
    -c 10 -o vlan_${vlan}.pcap
done
```

### Priority Flow Control (PFC) Frames

```bash
# Basic PFC frame (pause all priorities)
python frame_generator.py \
  --pfc \
  --pfc-priority-vector 0xFF \
  --pfc-pause-times 65535 65535 65535 65535 65535 65535 65535 65535 \
  -o pfc_all.pcap

# PFC for specific priorities (0-3)
python frame_generator.py \
  --pfc \
  --pfc-priority-vector 0x0F \
  --pfc-pause-times 65535 65535 65535 65535 0 0 0 0 \
  -o pfc_priorities_0-3.pcap

# PFC with VLAN tag
python frame_generator.py \
  --pfc \
  --vlan-id 100 \
  --pfc-priority-vector 0xFF \
  --pfc-pause-times 65535 0 0 0 0 0 0 0 \
  -o pfc_vlan.pcap
```

**PFC Parameters:**
- `--pfc-priority-vector`: 8-bit hex value where each bit represents a priority class (0-7)
  - 0x01 = Priority 0 only
  - 0x0F = Priorities 0-3
  - 0xFF = All priorities
- `--pfc-pause-times`: Eight 16-bit values (0-65535) representing pause quanta for each priority

### Jumbo Frames

```bash
# Standard jumbo frame (9000 bytes)
python frame_generator.py \
  --jumbo \
  --jumbo-size 9000 \
  -o jumbo.pcap

# Jumbo frame with VLAN
python frame_generator.py \
  --jumbo \
  --jumbo-size 9000 \
  --vlan-id 100 \
  -o jumbo_vlan.pcap

# Custom jumbo size
python frame_generator.py \
  --jumbo \
  --jumbo-size 8000 \
  -c 10 -o jumbo_8k.pcap
```

### Custom Payloads

```bash
# Custom payload
python frame_generator.py \
  --payload "Custom payload data" \
  -o custom.pcap

# Fixed payload size
python frame_generator.py \
  --payload-size 1500 \
  -c 100 -o fixed_size.pcap
```

### Direct Sending

```bash
# Generate and send directly (requires root)
sudo python frame_generator.py \
  --vlan-id 100 \
  --send \
  -i eth0 \
  -c 1000

# Send with verbose output
sudo python frame_generator.py \
  --vlan-id 200 \
  --send \
  -i eth0 \
  -c 100 \
  --verbose
```

## Traffic Sender Usage

### Basic Syntax

```bash
sudo python traffic_sender.py -i INTERFACE [MODE] [OPTIONS]
```

**Note:** Traffic sending requires root/administrator privileges.

### Line-Rate Mode

Send traffic at maximum possible rate:

```bash
# Send for 10 seconds
sudo python traffic_sender.py \
  -i eth0 \
  --line-rate \
  --duration 10

# Send indefinitely (Ctrl+C to stop)
sudo python traffic_sender.py \
  -i eth0 \
  --line-rate

# With statistics every 5 seconds
sudo python traffic_sender.py \
  -i eth0 \
  --line-rate \
  --duration 30 \
  --stats-interval 5 \
  --verbose
```

### Constant Bit Rate (CBR) Mode

Send at a fixed packet rate:

```bash
# 1 million packets per second
sudo python traffic_sender.py \
  -i eth0 \
  --cbr \
  --rate 1000000 \
  --count 1000000

# 100K pps for 1 minute
sudo python traffic_sender.py \
  -i eth0 \
  --cbr \
  --rate 100000 \
  --count 6000000

# With VLAN tagging
sudo python traffic_sender.py \
  -i eth0 \
  --cbr \
  --rate 500000 \
  --count 5000000 \
  --vlan-id 100
```

### Burst Mode

Send packets in bursts:

```bash
# 1000 packets per burst, 0.1 second interval
sudo python traffic_sender.py \
  -i eth0 \
  --burst \
  --burst-size 1000 \
  --burst-interval 0.1

# Large bursts
sudo python traffic_sender.py \
  -i eth0 \
  --burst \
  --burst-size 10000 \
  --burst-interval 1.0 \
  --verbose
```

### Traffic Patterns

#### Simple Pattern (default)

```bash
sudo python traffic_sender.py \
  -i eth0 \
  --line-rate \
  --pattern simple \
  --payload-size 1500 \
  --duration 10
```

#### VLAN Pattern

Generate traffic with multiple VLAN IDs:

```bash
sudo python traffic_sender.py \
  -i eth0 \
  --line-rate \
  --pattern vlan \
  --vlan-ids 100 200 300 400 \
  --duration 30
```

#### Mixed Size Pattern

Send frames of varying sizes:

```bash
sudo python traffic_sender.py \
  -i eth0 \
  --line-rate \
  --pattern mixed \
  --sizes 64 256 512 1024 1500 \
  --loop \
  --duration 60
```

#### Jumbo Frame Pattern

```bash
sudo python traffic_sender.py \
  -i eth0 \
  --line-rate \
  --pattern jumbo \
  --jumbo-size 9000 \
  --duration 30
```

#### PFC Pattern

```bash
sudo python traffic_sender.py \
  -i eth0 \
  --cbr \
  --rate 1000 \
  --pattern pfc \
  --count 10000
```

### Combining Options

```bash
# Jumbo frames with VLAN at line rate
sudo python traffic_sender.py \
  -i eth0 \
  --line-rate \
  --pattern jumbo \
  --jumbo-size 9000 \
  --vlan-id 100 \
  --vlan-priority 5 \
  --duration 60 \
  --verbose

# Mixed pattern with VLAN looping
sudo python traffic_sender.py \
  -i eth0 \
  --cbr \
  --rate 500000 \
  --pattern mixed \
  --sizes 512 1024 1500 \
  --vlan-id 200 \
  --loop \
  --count 5000000
```

## API Reference

### ethernet_utils Module

#### `create_base_frame(src_mac, dst_mac, payload=b"")`

Create a base Ethernet II frame.

**Parameters:**
- `src_mac` (str): Source MAC address (format: "xx:xx:xx:xx:xx:xx")
- `dst_mac` (str): Destination MAC address
- `payload` (bytes): Frame payload

**Returns:** Scapy Ether packet

#### `add_vlan_tag(frame, vlan_config)`

Add VLAN tag to an Ethernet frame.

**Parameters:**
- `frame`: Scapy Ether packet
- `vlan_config`: VLANConfig object

**Returns:** Scapy Ether/Dot1Q packet

#### `create_pfc_frame(src_mac, dst_mac, priority_enable_vector=0x00, pause_times=None)`

Create a Priority Flow Control frame.

**Parameters:**
- `src_mac` (str): Source MAC address
- `dst_mac` (str): Destination MAC address
- `priority_enable_vector` (int): 8-bit priority enable vector
- `pause_times` (list): List of 8 pause quanta values (0-65535)

**Returns:** Scapy packet with PFC frame

#### `create_jumbo_frame(src_mac, dst_mac, payload_size, vlan_config=None)`

Create a jumbo frame with specified payload size.

**Parameters:**
- `src_mac` (str): Source MAC address
- `dst_mac` (str): Destination MAC address
- `payload_size` (int): Payload size in bytes
- `vlan_config` (VLANConfig, optional): VLAN configuration

**Returns:** Scapy packet

#### `VLANConfig(vlan_id=0, priority=0, cfi=0)`

VLAN configuration class.

**Parameters:**
- `vlan_id` (int): VLAN ID (0-4095)
- `priority` (int): Priority/CoS (0-7)
- `cfi` (int): Canonical Format Indicator (0 or 1)

## Advanced Examples

### Generate Test Suite

```bash
#!/bin/bash
# Generate comprehensive test suite

# Basic frames
python frame_generator.py -c 100 -o test_basic.pcap

# VLAN frames
for vlan in {1..10}; do
  python frame_generator.py \
    --vlan-id $((vlan * 100)) \
    -c 10 -o test_vlan_${vlan}.pcap
done

# PFC frames
python frame_generator.py \
  --pfc \
  --pfc-priority-vector 0xFF \
  --pfc-pause-times 65535 0 0 0 0 0 0 0 \
  -c 100 -o test_pfc.pcap

# Jumbo frames
python frame_generator.py \
  --jumbo \
  --jumbo-size 9000 \
  -c 10 -o test_jumbo.pcap
```

### Performance Benchmark Script

```bash
#!/bin/bash
# Benchmark script for Packet.net

INTERFACE="eth0"
DURATION=60

echo "Setting up interface..."
sudo ip link set dev $INTERFACE mtu 9000
sudo ethtool -G $INTERFACE rx 4096 tx 4096

echo "Running line-rate test..."
sudo python traffic_sender.py \
  -i $INTERFACE \
  --line-rate \
  --pattern jumbo \
  --jumbo-size 9000 \
  --duration $DURATION \
  --verbose > benchmark_$(date +%s).log
```

### Automated Traffic Generation

```python
#!/usr/bin/env python3
import subprocess
import time

def run_traffic_test(interface, pattern, duration):
    cmd = [
        "sudo", "python", "traffic_sender.py",
        "-i", interface,
        "--line-rate",
        "--pattern", pattern,
        "--duration", str(duration),
        "--verbose"
    ]
    subprocess.run(cmd)

# Run test suite
interfaces = ["eth0", "eth1"]
patterns = ["simple", "vlan", "jumbo", "mixed"]

for interface in interfaces:
    for pattern in patterns:
        print(f"Testing {interface} with {pattern} pattern...")
        run_traffic_test(interface, pattern, 30)
        time.sleep(5)  # Cooldown period
```

## Performance Tuning

### System Configuration

1. **Increase Ring Buffers:**
```bash
sudo ethtool -G eth0 rx 4096 tx 4096
```

2. **Enable Jumbo Frames:**
```bash
sudo ip link set dev eth0 mtu 9000
```

3. **Disable Offloading (if needed):**
```bash
sudo ethtool -K eth0 gro off gso off tso off
```

4. **CPU Affinity (for multi-threaded):**
```bash
taskset -c 0-3 python traffic_sender.py -i eth0 --line-rate
```

5. **Increase Socket Buffers:**
```bash
sudo sysctl -w net.core.rmem_max=134217728
sudo sysctl -w net.core.wmem_max=134217728
```

### Scapy Performance Tips

- Use larger frames (jumbo frames) for better throughput
- Minimize packet processing overhead
- Consider using multiple threads/processes
- For maximum performance, consider DPDK instead of Scapy

### Packet.net Specific

- Use the correct high-speed interface (check with `ip link show`)
- Enable SR-IOV if available
- Use dedicated CPU cores for packet processing
- Monitor CPU and network utilization with `top` and `iftop`

## Troubleshooting

See the main README.md for common troubleshooting steps.

