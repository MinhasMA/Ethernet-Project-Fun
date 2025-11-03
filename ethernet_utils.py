"""
Ethernet Utilities for 100GBASE-R Frame Generation

This module provides utilities for constructing valid 100GBASE-R frames
with VLAN tagging and Priority Flow Control (PFC) support.
"""

from scapy.all import Ether, Dot1Q, Raw
from scapy.packet import Packet
import struct

# 100GBASE-R frame size limits
MIN_FRAME_SIZE = 64  # Minimum Ethernet frame size (bytes)
MAX_FRAME_SIZE = 9216  # Maximum jumbo frame size for 100GBASE-R (bytes)
STANDARD_MTU = 1500  # Standard Ethernet MTU
MAX_PAYLOAD_SIZE = MAX_FRAME_SIZE - 18  # Subtract Ethernet header (no FCS)


class VLANConfig:
    """Configuration for VLAN tagging"""
    def __init__(self, vlan_id=0, priority=0, cfi=0):
        """
        Args:
            vlan_id: VLAN ID (0-4095)
            priority: Priority/CoS (0-7)
            cfi: Canonical Format Indicator (0 or 1)
        """
        self.vlan_id = vlan_id & 0xFFF  # 12 bits
        self.priority = priority & 0x7  # 3 bits
        self.cfi = cfi & 0x1  # 1 bit
        
    def to_dot1q_value(self):
        """Convert to Dot1Q tag value"""
        return (self.priority << 13) | (self.cfi << 12) | self.vlan_id


def create_base_frame(src_mac, dst_mac, payload=b""):
    """
    Create a base Ethernet II frame for 100GBASE-R.
    
    Args:
        src_mac: Source MAC address (string format "xx:xx:xx:xx:xx:xx")
        dst_mac: Destination MAC address (string format "xx:xx:xx:xx:xx:xx")
        payload: Frame payload bytes
        
    Returns:
        Scapy Ether packet
    """
    frame = Ether(src=src_mac, dst=dst_mac) / Raw(payload)
    return frame


def add_vlan_tag(frame, vlan_config):
    """
    Add VLAN tag to an Ethernet frame.
    
    Args:
        frame: Scapy Ether packet
        vlan_config: VLANConfig object
        
    Returns:
        Scapy Ether/Dot1Q packet
    """
    if not isinstance(frame, Ether):
        raise ValueError("Frame must be an Ethernet frame")
    
    # Extract payload from existing frame
    payload = frame.payload
    
    # Create new frame with VLAN tag
    vlan_frame = (Ether(src=frame.src, dst=frame.dst) /
                  Dot1Q(vlan=vlan_config.vlan_id,
                        prio=vlan_config.priority,
                        id=frame.id) /
                  payload)
    
    return vlan_frame


def create_pfc_frame(src_mac, dst_mac, priority_enable_vector=0x00, pause_times=None):
    """
    Create a Priority Flow Control (PFC) frame per IEEE 802.1Qbb.
    
    PFC frames use EtherType 0x8808 (802.3x Flow Control) with
    Opcode 0x0101 (PFC).
    
    Args:
        src_mac: Source MAC address
        dst_mac: Destination MAC address (typically 01:80:C2:00:00:01 for link-local)
        priority_enable_vector: 8-bit vector indicating enabled priority classes (bit per priority 0-7)
        pause_times: List of 8 pause quanta values (one per priority), each 2 bytes
        
    Returns:
        Scapy packet with PFC frame
    """
    if pause_times is None:
        pause_times = [0] * 8
    
    if len(pause_times) != 8:
        raise ValueError("pause_times must contain exactly 8 values")
    
    # PFC destination MAC (link-local multicast)
    pfc_dst_mac = "01:80:C2:00:00:01"
    
    # PFC frame structure:
    # - Ethernet header
    # - EtherType: 0x8808 (802.3x Flow Control)
    # - Opcode: 0x0101 (PFC)
    # - Priority Enable Vector: 1 byte
    # - Pause times: 8 * 2 bytes (one per priority class)
    # - Reserved: 42 bytes (to reach minimum frame size)
    
    pfc_opcode = struct.pack(">H", 0x0101)  # Opcode for PFC
    priority_vector = struct.pack("B", priority_enable_vector & 0xFF)
    
    pause_bytes = b""
    for pause_time in pause_times:
        pause_bytes += struct.pack(">H", pause_time & 0xFFFF)
    
    # Remaining bytes to reach minimum frame size
    reserved_bytes = b"\x00" * (MIN_FRAME_SIZE - 18 - 1 - 2 - len(priority_vector) - len(pause_bytes))
    
    pfc_payload = pfc_opcode + priority_vector + pause_bytes + reserved_bytes
    
    # Create frame with custom EtherType
    frame = Ether(src=src_mac, dst=pfc_dst_mac, type=0x8808) / Raw(pfc_payload)
    
    return frame


def create_vlan_pfc_frame(src_mac, dst_mac, vlan_config, priority_enable_vector=0x00, pause_times=None):
    """
    Create a PFC frame with VLAN tagging.
    
    Args:
        src_mac: Source MAC address
        dst_mac: Destination MAC address
        vlan_config: VLANConfig object
        priority_enable_vector: 8-bit vector for enabled priority classes
        pause_times: List of 8 pause quanta values
        
    Returns:
        Scapy packet with VLAN-tagged PFC frame
    """
    pfc_frame = create_pfc_frame(src_mac, dst_mac, priority_enable_vector, pause_times)
    
    # Note: PFC frames typically use link-local MAC which may not work with VLAN
    # This is a simplified version. Real implementations may need special handling.
    if vlan_config.vlan_id > 0:
        return add_vlan_tag(pfc_frame, vlan_config)
    
    return pfc_frame


def calculate_padding(frame_size):
    """
    Calculate required padding to meet minimum frame size.
    
    Args:
        frame_size: Current frame size (without padding)
        
    Returns:
        Number of padding bytes needed
    """
    if frame_size < MIN_FRAME_SIZE:
        return MIN_FRAME_SIZE - frame_size
    return 0


def validate_frame_size(frame):
    """
    Validate that frame meets size requirements.
    
    Args:
        frame: Scapy packet
        
    Returns:
        tuple: (is_valid, actual_size, min_size, max_size)
    """
    frame_bytes = bytes(frame)
    frame_size = len(frame_bytes)
    
    is_valid = MIN_FRAME_SIZE <= frame_size <= MAX_FRAME_SIZE
    
    return (is_valid, frame_size, MIN_FRAME_SIZE, MAX_FRAME_SIZE)


def create_jumbo_frame(src_mac, dst_mac, payload_size, vlan_config=None):
    """
    Create a jumbo frame with specified payload size.
    
    Args:
        src_mac: Source MAC address
        dst_mac: Destination MAC address
        payload_size: Desired payload size in bytes
        vlan_config: Optional VLANConfig object
        
    Returns:
        Scapy packet
    """
    if payload_size > MAX_PAYLOAD_SIZE:
        raise ValueError(f"Payload size {payload_size} exceeds maximum {MAX_PAYLOAD_SIZE}")
    
    # Generate payload
    payload = b"X" * payload_size
    
    # Create base frame
    frame = create_base_frame(src_mac, dst_mac, payload)
    
    # Add VLAN tag if specified
    if vlan_config and vlan_config.vlan_id > 0:
        frame = add_vlan_tag(frame, vlan_config)
    
    # Add padding if needed
    frame_size = len(bytes(frame))
    padding_needed = calculate_padding(frame_size)
    
    if padding_needed > 0:
        frame = frame / Raw(b"\x00" * padding_needed)
    
    return frame


def get_frame_info(frame):
    """
    Get detailed information about a frame.
    
    Args:
        frame: Scapy packet
        
    Returns:
        dict with frame information
    """
    frame_bytes = bytes(frame)
    frame_size = len(frame_bytes)
    
    info = {
        "size": frame_size,
        "src_mac": frame.src if hasattr(frame, 'src') else "N/A",
        "dst_mac": frame.dst if hasattr(frame, 'dst') else "N/A",
        "has_vlan": Dot1Q in frame,
        "ethertype": hex(frame.type) if hasattr(frame, 'type') else "N/A",
    }
    
    if Dot1Q in frame:
        vlan_layer = frame[Dot1Q]
        info["vlan_id"] = vlan_layer.vlan
        info["vlan_priority"] = vlan_layer.prio
    
    return info

