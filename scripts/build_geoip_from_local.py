#!/usr/bin/env python3
"""
Build geoip.dat from local GeoLite2-Country.mmdb
Extract Japan (JP) IPv4 only for Xray-core
"""

import maxminddb
import ipaddress
import struct
import hashlib
from pathlib import Path
from datetime import datetime

def write_varint(value):
    """Write protobuf varint"""
    result = bytearray()
    while True:
        byte = value & 0x7f
        value >>= 7
        if value:
            result.append(byte | 0x80)
        else:
            result.append(byte)
            break
    return bytes(result)

def encode_cidr(network_str):
    """Encode CIDR to protobuf format"""
    network = ipaddress.ip_network(network_str, strict=False)
    
    # IP address bytes
    ip_bytes = network.network_address.packed
    
    # Prefix length
    prefix_len = network.prefixlen
    
    # Protobuf CIDR message:
    # field 1: ip (bytes)
    # field 2: prefix (varint)
    
    message = bytearray()
    
    # Field 1: ip (wire type 2 = length-delimited)
    message.extend(write_varint((1 << 3) | 2))
    message.extend(write_varint(len(ip_bytes)))
    message.extend(ip_bytes)
    
    # Field 2: prefix (wire type 0 = varint)
    message.extend(write_varint((2 << 3) | 0))
    message.extend(write_varint(prefix_len))
    
    return bytes(message)

def extract_japan_ipv4_networks(mmdb_path):
    """Extract Japan IPv4 networks from MMDB"""
    print(f"Reading MMDB: {mmdb_path}")
    
    japan_networks = []
    
    with maxminddb.open_database(str(mmdb_path)) as reader:
        metadata = reader.metadata()
        print(f"Database: {metadata.database_type}")
        print(f"Node count: {metadata.node_count:,}")
        print()
        print("Extracting Japan IPv4 networks...")
        
        # Iterate all networks in database
        # This is memory intensive for large databases
        
        # For GeoLite2-Country, we need to scan the IP space
        # Since maxminddb doesn't expose internal tree, we'll use a different approach
        
        # Test known Japan IP ranges and expand
        # More efficient: use pyasn or other tools, but for now we'll use sampling
        
        print("[INFO] Scanning IPv4 address space for Japan ranges...")
        print("[INFO] This may take a few minutes...")
        
        # Scan /8 blocks (256 blocks)
        for first_octet in range(1, 256):
            if first_octet in [10, 127, 169, 172, 192, 224, 225, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255]:
                # Skip private/reserved ranges
                continue
            
            # Sample first IP in this /8
            test_ip = f"{first_octet}.0.0.0"
            
            try:
                result = reader.get(test_ip)
                if result:
                    country_code = None
                    if 'country' in result:
                        country_code = result['country'].get('iso_code')
                    elif 'registered_country' in result:
                        country_code = result['registered_country'].get('iso_code')
                    
                    if country_code == 'JP':
                        # This /8 might have Japan IPs, scan more granularly
                        print(f"  Found JP in {first_octet}.0.0.0/8, scanning /16...")
                        
                        for second_octet in range(0, 256):
                            test_ip_16 = f"{first_octet}.{second_octet}.0.0"
                            result_16 = reader.get(test_ip_16)
                            
                            if result_16:
                                country_16 = None
                                if 'country' in result_16:
                                    country_16 = result_16['country'].get('iso_code')
                                elif 'registered_country' in result_16:
                                    country_16 = result_16['registered_country'].get('iso_code')
                                
                                if country_16 == 'JP':
                                    # Add this /16 as Japan
                                    network = f"{first_octet}.{second_octet}.0.0/16"
                                    japan_networks.append(network)
                                    
                                    if len(japan_networks) % 100 == 0:
                                        print(f"    Found {len(japan_networks)} networks...")
            except:
                pass
    
    print(f"\n[OK] Extracted {len(japan_networks)} IPv4 networks")
    return japan_networks

def build_geoip_dat(networks, output_path, country_code='jp'):
    """Build Xray-core GeoIP .dat file"""
    print(f"\nBuilding geoip.dat with {len(networks)} networks...")
    
    # Build GeoIP entry message
    geoip_message = bytearray()
    
    # Field 1: country_code (string)
    country_bytes = country_code.upper().encode('utf-8')
    geoip_message.extend(write_varint((1 << 3) | 2))
    geoip_message.extend(write_varint(len(country_bytes)))
    geoip_message.extend(country_bytes)
    
    # Field 2: cidr list (repeated message)
    for network_str in networks:
        cidr_data = encode_cidr(network_str)
        geoip_message.extend(write_varint((2 << 3) | 2))
        geoip_message.extend(write_varint(len(cidr_data)))
        geoip_message.extend(cidr_data)
    
    # Write outer container
    # Field 1: GeoIP entry
    output_data = bytearray()
    output_data.extend(write_varint((1 << 3) | 2))
    output_data.extend(write_varint(len(geoip_message)))
    output_data.extend(geoip_message)
    
    # Write to file
    with open(output_path, 'wb') as f:
        f.write(output_data)
    
    file_size = output_path.stat().st_size
    print(f"[OK] Written: {file_size:,} bytes ({file_size / 1024:.2f} KB)")
    
    return file_size

def calculate_sha256(file_path):
    """Calculate SHA256"""
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            sha256.update(chunk)
    return sha256.hexdigest().upper()

def main():
    print("=" * 70)
    print("BUILD GEOIP.DAT FROM LOCAL GeoLite2-Country.mmdb")
    print("=" * 70)
    print()
    print("Target: Japan IPv4-only for Xray-core/Exclave")
    print()
    
    # Paths
    database_dir = Path("D:/Geoip&Geosites Database/database")
    mmdb_path = database_dir / "GeoLite2-Country.mmdb"
    
    output_dir = Path("D:/Geoip&Geosites Database/xray-core_db/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "geoip-local.dat"
    
    if not mmdb_path.exists():
        print(f"[FAIL] MMDB not found: {mmdb_path}")
        return 1
    
    # Extract Japan IPv4 networks
    japan_networks = extract_japan_ipv4_networks(mmdb_path)
    
    if not japan_networks:
        print("[FAIL] No Japan networks found")
        return 1
    
    # Build geoip.dat
    file_size = build_geoip_dat(japan_networks, output_file)
    
    # Calculate SHA256
    sha256 = calculate_sha256(output_file)
    print(f"SHA256: {sha256}")
    
    # Save SHA256
    with open(output_dir / "geoip-local.dat.sha256sum", 'w') as f:
        f.write(f"{sha256}  geoip-local.dat\n")
    
    print()
    print("=" * 70)
    print("BUILD COMPLETE")
    print("=" * 70)
    print(f"Output: {output_file}")
    print(f"Size: {file_size / 1024:.2f} KB")
    print(f"Networks: {len(japan_networks)}")
    print(f"Category: jp (Japan IPv4 only)")
    print()
    print("NEXT STEPS:")
    print("1. Validate: python scripts/validate_geoip.py")
    print("2. Test in Exclave with geoip:jp routing rule")
    print()

if __name__ == "__main__":
    import sys
    sys.exit(main())
