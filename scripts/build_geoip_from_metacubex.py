#!/usr/bin/env python3
"""
Build jp.dat from MetaCubeX geoip-lite.dat
Extract only JP category and compare with current jp.dat
"""

import struct
import sys
import hashlib
from pathlib import Path

def read_varint(f):
    """Read protobuf varint"""
    result = 0
    shift = 0
    while True:
        byte = f.read(1)
        if not byte:
            return None
        b = byte[0]
        result |= (b & 0x7f) << shift
        if not (b & 0x80):
            return result
        shift += 7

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

def skip_field(f, wire_type):
    """Skip a protobuf field"""
    if wire_type == 0:  # Varint
        read_varint(f)
    elif wire_type == 1:  # 64-bit
        f.read(8)
    elif wire_type == 2:  # Length-delimited
        length = read_varint(f)
        if length is not None:
            f.read(length)
    elif wire_type == 5:  # 32-bit
        f.read(4)

def extract_jp_category(input_file):
    """Extract JP category from geoip-lite.dat"""
    jp_data = None
    
    with open(input_file, 'rb') as f:
        file_size = Path(input_file).stat().st_size
        
        while f.tell() < file_size:
            tag = read_varint(f)
            if tag is None:
                break
                
            field_number = tag >> 3
            wire_type = tag & 0x07
            
            if wire_type == 2:  # Length-delimited (GeoIP entry)
                length = read_varint(f)
                if length is None:
                    break
                    
                start_pos = f.tell()
                end_pos = start_pos + length
                
                # Read the entire message
                message_data = f.read(length)
                
                # Parse to check if it's JP
                temp_f = BytesIOWrapper(message_data)
                country_code = None
                cidrs = []
                
                while temp_f.tell() < len(message_data):
                    inner_tag = read_varint(temp_f)
                    if inner_tag is None:
                        break
                        
                    inner_field = inner_tag >> 3
                    inner_wire = inner_tag & 0x07
                    
                    if inner_field == 1 and inner_wire == 2:  # country code
                        name_length = read_varint(temp_f)
                        if name_length:
                            country_code = temp_f.read(name_length).decode('utf-8', errors='ignore')
                    elif inner_field == 2 and inner_wire == 2:  # CIDR entry
                        cidr_length = read_varint(temp_f)
                        if cidr_length:
                            cidrs.append(temp_f.read(cidr_length))
                    else:
                        skip_field(temp_f, inner_wire)
                
                # If this is JP, save the entire message
                if country_code and country_code.upper() == 'JP':
                    jp_data = {
                        'country_code': country_code,
                        'message_data': message_data,
                        'cidr_count': len(cidrs)
                    }
                    break  # Found JP, stop searching
            else:
                skip_field(f, wire_type)
    
    return jp_data

class BytesIOWrapper:
    """Simple wrapper for bytes to work like file object"""
    def __init__(self, data):
        self.data = data
        self.pos = 0
    
    def read(self, n):
        result = self.data[self.pos:self.pos + n]
        self.pos += len(result)
        return result
    
    def tell(self):
        return self.pos

def write_geoip_dat(output_file, jp_data):
    """Write JP data to output file"""
    with open(output_file, 'wb') as f:
        # Write as a single GeoIP entry (field 1)
        # Tag: field_number=1, wire_type=2
        tag = (1 << 3) | 2
        f.write(write_varint(tag))
        
        # Length
        f.write(write_varint(len(jp_data['message_data'])))
        
        # Data
        f.write(jp_data['message_data'])

def calculate_sha256(file_path):
    """Calculate SHA256"""
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            sha256.update(chunk)
    return sha256.hexdigest().upper()

def count_cidrs(dat_file):
    """Count CIDRs in a geoip.dat file"""
    total_cidrs = 0
    
    with open(dat_file, 'rb') as f:
        file_size = Path(dat_file).stat().st_size
        
        while f.tell() < file_size:
            tag = read_varint(f)
            if tag is None:
                break
                
            field_number = tag >> 3
            wire_type = tag & 0x07
            
            if wire_type == 2:
                length = read_varint(f)
                if length is None:
                    break
                    
                start_pos = f.tell()
                end_pos = start_pos + length
                
                while f.tell() < end_pos:
                    inner_tag = read_varint(f)
                    if inner_tag is None:
                        break
                        
                    inner_field = inner_tag >> 3
                    inner_wire = inner_tag & 0x07
                    
                    if inner_field == 2 and inner_wire == 2:  # CIDR entry
                        total_cidrs += 1
                        skip_field(f, inner_wire)
                    else:
                        skip_field(f, inner_wire)
                
                f.seek(end_pos)
            else:
                skip_field(f, wire_type)
    
    return total_cidrs

def main():
    print("=" * 70)
    print("BUILD JP.DAT FROM METACUBEX GEOIP-LITE.DAT")
    print("=" * 70)
    print()
    
    # Paths
    input_file = Path("D:/Geoip&Geosites Database/xray-core_db/temp/geoip-lite.dat")
    output_file = Path("D:/Geoip&Geosites Database/xray-core_db/output/jp-metacubex.dat")
    current_jp_dat = Path("D:/Geoip&Geosites Database/xray-core_db/output/jp.dat")
    
    # Check input exists
    if not input_file.exists():
        print(f"❌ Input file not found: {input_file}")
        print("Run download_metacubex.py first")
        return 1
    
    print(f"Input: {input_file}")
    print(f"Output: {output_file}")
    print()
    
    # Extract JP category
    print("Extracting JP category from MetaCubeX geoip-lite.dat...")
    jp_data = extract_jp_category(input_file)
    
    if not jp_data:
        print("❌ JP category not found in input file")
        return 1
    
    print(f"✓ Found JP category with {jp_data['cidr_count']} CIDRs")
    print()
    
    # Write output
    print("Writing jp-metacubex.dat...")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    write_geoip_dat(output_file, jp_data)
    
    output_size = output_file.stat().st_size
    print(f"✓ Written: {output_size:,} bytes ({output_size / 1024:.2f} KB)")
    print()
    
    # Calculate SHA256
    print("Calculating SHA256...")
    sha256 = calculate_sha256(output_file)
    print(f"SHA256: {sha256}")
    
    # Save SHA256
    sha256_file = output_file.parent / f"{output_file.name}.sha256sum"
    with open(sha256_file, 'w') as f:
        f.write(f"{sha256}  {output_file.name}\n")
    print(f"✓ SHA256 saved: {sha256_file}")
    print()
    
    # Compare with current jp.dat
    print("=" * 70)
    print("COMPARISON WITH CURRENT JP.DAT")
    print("=" * 70)
    print()
    
    if current_jp_dat.exists():
        current_size = current_jp_dat.stat().st_size
        current_sha256 = calculate_sha256(current_jp_dat)
        
        # Count CIDRs in both files
        print("Counting CIDRs...")
        current_cidrs = count_cidrs(current_jp_dat)
        metacubex_cidrs = count_cidrs(output_file)
        
        print(f"{'Source':<30} {'CIDRs':<10} {'Size':<15} {'SHA256':<20}")
        print("-" * 70)
        print(f"{'Current (ip66.mmdb)':<30} {current_cidrs:<10} {current_size / 1024:>10.2f} KB   {current_sha256[:16]}...")
        print(f"{'MetaCubeX (geoip-lite)':<30} {metacubex_cidrs:<10} {output_size / 1024:>10.2f} KB   {sha256[:16]}...")
        print()
        
        # Analysis
        print("=" * 70)
        print("ANALYSIS")
        print("=" * 70)
        print()
        
        if current_cidrs > metacubex_cidrs:
            diff = current_cidrs - metacubex_cidrs
            pct = (diff / current_cidrs) * 100
            print(f"⚠ Current jp.dat has {diff} MORE CIDRs ({pct:.1f}% more coverage)")
            print(f"  - Current: {current_cidrs} CIDRs")
            print(f"  - MetaCubeX: {metacubex_cidrs} CIDRs")
            print()
            print("Implications:")
            print("  ✓ Current (ip66.mmdb) has broader coverage")
            print("  ✓ May include more ISPs and smaller networks")
            print("  ⚠ MetaCubeX is more curated (lite version)")
        elif metacubex_cidrs > current_cidrs:
            diff = metacubex_cidrs - current_cidrs
            pct = (diff / metacubex_cidrs) * 100
            print(f"✓ MetaCubeX has {diff} MORE CIDRs ({pct:.1f}% more coverage)")
            print(f"  - MetaCubeX: {metacubex_cidrs} CIDRs")
            print(f"  - Current: {current_cidrs} CIDRs")
            print()
            print("Implications:")
            print("  ✓ MetaCubeX may have better/newer data")
            print("  ⚠ Need to verify data quality")
        else:
            print("✓ Both files have SAME CIDR count")
            if current_sha256 == sha256:
                print("✓ Files are IDENTICAL")
            else:
                print("⚠ Different SHA256 - CIDRs may be different or ordered differently")
        
        print()
        print("=" * 70)
        print("RECOMMENDATION")
        print("=" * 70)
        print()
        
        if current_cidrs > metacubex_cidrs:
            print("KEEP current jp.dat (from ip66.mmdb) because:")
            print(f"  1. ✓ Broader coverage ({current_cidrs} vs {metacubex_cidrs} CIDRs)")
            print("  2. ✓ Already tested and working in V2RayNG")
            print("  3. ✓ ip66.mmdb is comprehensive (Globio-Country-ASN)")
            print()
            print("MetaCubeX geoip-lite.dat:")
            print("  - Can be used as lightweight alternative")
            print("  - Charter v1.1 requirement satisfied (inspected)")
            print("  - Suitable for resource-constrained devices")
        else:
            print("CONSIDER MetaCubeX jp.dat because:")
            print(f"  1. ✓ More/equal CIDRs ({metacubex_cidrs} vs {current_cidrs})")
            print("  2. ✓ Charter v1.1 primary source")
            print("  3. ✓ Lightweight and curated")
            print()
            print("NEXT: Test in V2RayNG before switching")
    else:
        print(f"⚠ Current jp.dat not found: {current_jp_dat}")
        print("Cannot compare")
    
    print()
    print("=" * 70)
    print(f"✓ jp-metacubex.dat created: {output_file}")
    print("=" * 70)

if __name__ == "__main__":
    sys.exit(main())
