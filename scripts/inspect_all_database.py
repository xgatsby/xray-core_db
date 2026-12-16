#!/usr/bin/env python3
"""
Complete inspection of all database files
Checks MMDB files and DAT files for content and categories
"""

import struct
import sys
from pathlib import Path
import maxminddb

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

def extract_geosite_categories(dat_file):
    """Extract category names from geosite.dat format"""
    categories = []
    
    try:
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
                    
                    category_name = None
                    domain_count = 0
                    
                    while f.tell() < end_pos:
                        inner_tag = read_varint(f)
                        if inner_tag is None:
                            break
                            
                        inner_field = inner_tag >> 3
                        inner_wire = inner_tag & 0x07
                        
                        if inner_field == 1 and inner_wire == 2:
                            name_length = read_varint(f)
                            if name_length:
                                category_name = f.read(name_length).decode('utf-8', errors='ignore')
                        elif inner_field == 2 and inner_wire == 2:
                            domain_count += 1
                            skip_field(f, inner_wire)
                        else:
                            skip_field(f, inner_wire)
                    
                    if category_name:
                        categories.append({
                            'name': category_name,
                            'count': domain_count
                        })
                    
                    f.seek(end_pos)
                else:
                    skip_field(f, wire_type)
    except Exception as e:
        return None, str(e)
    
    return categories, None

def extract_geoip_categories(dat_file):
    """Extract country codes from geoip.dat format"""
    categories = []
    
    try:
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
                    
                    country_code = None
                    cidr_count = 0
                    
                    while f.tell() < end_pos:
                        inner_tag = read_varint(f)
                        if inner_tag is None:
                            break
                            
                        inner_field = inner_tag >> 3
                        inner_wire = inner_tag & 0x07
                        
                        if inner_field == 1 and inner_wire == 2:
                            name_length = read_varint(f)
                            if name_length:
                                country_code = f.read(name_length).decode('utf-8', errors='ignore')
                        elif inner_field == 2 and inner_wire == 2:
                            cidr_count += 1
                            skip_field(f, inner_wire)
                        else:
                            skip_field(f, inner_wire)
                    
                    if country_code:
                        categories.append({
                            'name': country_code,
                            'count': cidr_count
                        })
                    
                    f.seek(end_pos)
                else:
                    skip_field(f, wire_type)
    except Exception as e:
        return None, str(e)
    
    return categories, None

def inspect_mmdb(mmdb_file):
    """Inspect MMDB file"""
    try:
        with maxminddb.open_database(mmdb_file) as reader:
            metadata = reader.metadata()
            
            # Try to get sample data
            test_ips = ['8.8.8.8', '133.237.0.1', '1.1.1.1']
            samples = {}
            for ip in test_ips:
                try:
                    result = reader.get(ip)
                    if result:
                        samples[ip] = result
                except:
                    pass
            
            return {
                'database_type': metadata.database_type,
                'build_epoch': metadata.build_epoch,
                'binary_format_version': f"{metadata.binary_format_major_version}.{metadata.binary_format_minor_version}",
                'ip_version': metadata.ip_version,
                'node_count': metadata.node_count,
                'record_size': metadata.record_size,
                'samples': samples
            }, None
    except Exception as e:
        return None, str(e)

def main():
    database_dir = Path("D:/Geoip&Geosites Database/database")
    
    print("=" * 80)
    print("COMPLETE DATABASE INSPECTION")
    print("=" * 80)
    print()
    
    files = sorted(database_dir.glob("*"))
    
    for file_path in files:
        if file_path.is_file():
            file_size = file_path.stat().st_size
            
            print("-" * 80)
            print(f"FILE: {file_path.name}")
            print("-" * 80)
            print(f"Size: {file_size:,} bytes ({file_size / 1024:.2f} KB)")
            print(f"Modified: {file_path.stat().st_mtime}")
            print()
            
            # Check file type and inspect
            if file_path.suffix == '.mmdb':
                print("Type: MaxMind Database (MMDB)")
                print()
                info, error = inspect_mmdb(file_path)
                
                if error:
                    print(f"❌ Error reading MMDB: {error}")
                else:
                    print(f"Database Type: {info['database_type']}")
                    print(f"Binary Format: {info['binary_format_version']}")
                    print(f"IP Version: {info['ip_version']}")
                    print(f"Node Count: {info['node_count']:,}")
                    print(f"Record Size: {info['record_size']}")
                    print()
                    
                    if info['samples']:
                        print("Sample Lookups:")
                        for ip, result in info['samples'].items():
                            print(f"  {ip}: {result}")
                    
                    # Check for JP data
                    has_jp = False
                    if '133.237.0.1' in info['samples']:
                        result = info['samples']['133.237.0.1']
                        if isinstance(result, dict) and result.get('country', {}).get('iso_code') == 'JP':
                            has_jp = True
                            print()
                            print("✓ Contains Japan (JP) data")
                
            elif file_path.name == 'geosite.dat':
                print("Type: Geosite Database (Protobuf)")
                print()
                categories, error = extract_geosite_categories(file_path)
                
                if error:
                    print(f"❌ Error reading geosite: {error}")
                else:
                    print(f"Total Categories: {len(categories)}")
                    
                    # Check for jp and geo-jp
                    has_jp = any(cat['name'] == 'jp' for cat in categories)
                    has_geo_jp = any(cat['name'] == 'geo-jp' for cat in categories)
                    
                    print(f"Has 'jp':     {'✓ YES' if has_jp else '✗ NO'}")
                    print(f"Has 'geo-jp': {'✓ YES' if has_geo_jp else '✗ NO'}")
                    print()
                    
                    # Show first 10 categories
                    print("Categories (first 10):")
                    for cat in sorted(categories, key=lambda x: x['name'])[:10]:
                        print(f"  - {cat['name']} ({cat['count']} domains)")
                    
                    if len(categories) > 10:
                        print(f"  ... and {len(categories) - 10} more")
            
            elif file_path.name in ['geoip.dat', 'geoip-asn.dat', 'private.dat']:
                print("Type: GeoIP Database (Protobuf)")
                print()
                categories, error = extract_geoip_categories(file_path)
                
                if error:
                    print(f"❌ Error reading geoip: {error}")
                else:
                    print(f"Total Categories: {len(categories)}")
                    
                    # Check for JP
                    has_jp = any(cat['name'].upper() == 'JP' for cat in categories)
                    print(f"Has 'JP':     {'✓ YES' if has_jp else '✗ NO'}")
                    
                    if has_jp:
                        jp_cat = next(cat for cat in categories if cat['name'].upper() == 'JP')
                        print(f"JP CIDR count: {jp_cat['count']}")
                    
                    print()
                    print("Categories (first 10):")
                    for cat in sorted(categories, key=lambda x: x['name'])[:10]:
                        print(f"  - {cat['name']} ({cat['count']} CIDRs)")
                    
                    if len(categories) > 10:
                        print(f"  ... and {len(categories) - 10} more")
            
            else:
                print("Type: Unknown")
            
            print()
    
    print("=" * 80)
    print("INSPECTION COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    main()
