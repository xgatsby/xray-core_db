#!/usr/bin/env python3
"""
Inspect existing geosite.dat from database folder
Extracts categories and basic statistics
"""

import struct
import sys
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

def extract_categories(dat_file):
    """Extract category names from geosite.dat"""
    categories = []
    
    with open(dat_file, 'rb') as f:
        file_size = Path(dat_file).stat().st_size
        
        while f.tell() < file_size:
            # Read field tag
            tag = read_varint(f)
            if tag is None:
                break
                
            field_number = tag >> 3
            wire_type = tag & 0x07
            
            if wire_type == 2:  # Length-delimited (SiteGroup message)
                length = read_varint(f)
                if length is None:
                    break
                    
                start_pos = f.tell()
                end_pos = start_pos + length
                
                category_name = None
                domain_count = 0
                
                # Parse SiteGroup message
                while f.tell() < end_pos:
                    inner_tag = read_varint(f)
                    if inner_tag is None:
                        break
                        
                    inner_field = inner_tag >> 3
                    inner_wire = inner_tag & 0x07
                    
                    if inner_field == 1 and inner_wire == 2:  # tag field (category name)
                        name_length = read_varint(f)
                        if name_length:
                            category_name = f.read(name_length).decode('utf-8', errors='ignore')
                    elif inner_field == 2 and inner_wire == 2:  # domain field
                        domain_count += 1
                        skip_field(f, inner_wire)
                    else:
                        skip_field(f, inner_wire)
                
                if category_name:
                    categories.append({
                        'name': category_name,
                        'domains': domain_count
                    })
                
                # Ensure we're at the end of this message
                f.seek(end_pos)
            else:
                skip_field(f, wire_type)
    
    return categories

def main():
    database_file = Path("D:/Geoip&Geosites Database/database/geosite.dat")
    
    if not database_file.exists():
        print(f"❌ File not found: {database_file}")
        return 1
    
    print("=" * 70)
    print("GEOSITE.DAT INSPECTION - Existing Database File")
    print("=" * 70)
    print()
    
    # File info
    file_size = database_file.stat().st_size
    print(f"File: {database_file}")
    print(f"Size: {file_size:,} bytes ({file_size / 1024:.2f} KB)")
    print(f"Modified: {database_file.stat().st_mtime}")
    print()
    
    # Extract categories
    print("Extracting categories...")
    categories = extract_categories(database_file)
    
    if not categories:
        print("❌ No categories found or file format unrecognized")
        return 1
    
    print(f"✓ Found {len(categories)} categories")
    print()
    
    # Check for jp and geo-jp
    has_jp = any(cat['name'] == 'jp' for cat in categories)
    has_geo_jp = any(cat['name'] == 'geo-jp' for cat in categories)
    
    print("=" * 70)
    print("CATEGORY CHECK")
    print("=" * 70)
    print()
    print(f"Has 'jp' category:     {'✓ YES' if has_jp else '✗ NO'}")
    print(f"Has 'geo-jp' category: {'✓ YES' if has_geo_jp else '✗ NO'}")
    print()
    
    # List all categories
    print("=" * 70)
    print("ALL CATEGORIES")
    print("=" * 70)
    print()
    print(f"{'Category':<30} {'Domain Count':<15}")
    print("-" * 70)
    
    for cat in sorted(categories, key=lambda x: x['name']):
        print(f"{cat['name']:<30} {cat['domains']:<15}")
    
    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    print(f"Total categories: {len(categories)}")
    print(f"Total domains: {sum(cat['domains'] for cat in categories)}")
    print()
    
    if has_jp and has_geo_jp:
        print("✓ File contains both required categories (jp, geo-jp)")
        print("✓ This file can potentially be used directly")
        return 0
    else:
        print("✗ File is missing required categories")
        if not has_jp:
            print("  - Missing: jp")
        if not has_geo_jp:
            print("  - Missing: geo-jp")
        print()
        print("⚠ Need to build from external sources (V2Fly + CloudChaser)")
        return 1

if __name__ == "__main__":
    sys.exit(main())
