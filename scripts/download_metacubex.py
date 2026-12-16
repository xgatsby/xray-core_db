#!/usr/bin/env python3
"""
Download and inspect MetaCubeX geoip-lite.dat
Compare with existing sources
"""

import requests
import hashlib
import json
from pathlib import Path
from datetime import datetime

def download_file(url, output_path):
    """Download file from URL"""
    print(f"Downloading: {url}")
    response = requests.get(url, stream=True, timeout=30)
    response.raise_for_status()
    
    with open(output_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    
    file_size = output_path.stat().st_size
    print(f"✓ Downloaded: {file_size:,} bytes ({file_size / 1024:.2f} KB)")
    return file_size

def calculate_sha256(file_path):
    """Calculate SHA256 checksum"""
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            sha256.update(chunk)
    return sha256.hexdigest().upper()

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

def inspect_geoip_dat(dat_file):
    """Try to inspect as Xray GeoIP format"""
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
        
        return categories, None
    except Exception as e:
        return None, str(e)

def main():
    # Setup paths
    temp_dir = Path("D:/Geoip&Geosites Database/xray-core_db/temp")
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = temp_dir / "geoip-lite.dat"
    
    print("=" * 70)
    print("METACUBEX GEOIP-LITE.DAT DOWNLOAD & INSPECTION")
    print("=" * 70)
    print()
    
    # Download
    url = "https://cdn.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@release/geoip-lite.dat"
    
    try:
        file_size = download_file(url, output_file)
    except Exception as e:
        print(f"❌ Download failed: {e}")
        return 1
    
    print()
    
    # Calculate checksum
    print("Calculating SHA256...")
    sha256 = calculate_sha256(output_file)
    print(f"SHA256: {sha256}")
    print()
    
    # Inspect format
    print("Inspecting file format...")
    categories, error = inspect_geoip_dat(output_file)
    
    if error:
        print(f"❌ Not Xray GeoIP format or error: {error}")
        print()
        print("⚠ File may be in different format (sing-box, Mihomo, etc)")
        print("⚠ Requires format conversion or different parser")
        
        # Save metadata anyway
        metadata = {
            "source": "MetaCubeX meta-rules-dat",
            "url": url,
            "downloaded": datetime.now().isoformat(),
            "file": str(output_file),
            "size_bytes": file_size,
            "sha256": sha256,
            "format": "unknown_not_xray_compatible",
            "inspection_error": error
        }
    else:
        print(f"✓ File parsed as Xray GeoIP format")
        print(f"✓ Found {len(categories)} categories")
        print()
        
        # Check for JP
        has_jp = any(cat['name'].upper() == 'JP' for cat in categories)
        print(f"Has 'JP' category: {'✓ YES' if has_jp else '✗ NO'}")
        
        if has_jp:
            jp_cat = next(cat for cat in categories if cat['name'].upper() == 'JP')
            print(f"JP CIDR count: {jp_cat['count']}")
        
        print()
        print("Categories (first 10):")
        for cat in sorted(categories, key=lambda x: x['name'])[:10]:
            print(f"  - {cat['name']} ({cat['count']} CIDRs)")
        
        if len(categories) > 10:
            print(f"  ... and {len(categories) - 10} more")
        
        # Save metadata
        metadata = {
            "source": "MetaCubeX meta-rules-dat",
            "url": url,
            "downloaded": datetime.now().isoformat(),
            "file": str(output_file),
            "size_bytes": file_size,
            "sha256": sha256,
            "format": "xray_geoip_protobuf",
            "total_categories": len(categories),
            "has_jp": has_jp,
            "jp_cidr_count": jp_cat['count'] if has_jp else 0,
            "categories": [cat['name'] for cat in categories]
        }
    
    # Save metadata
    metadata_file = temp_dir / "geoip-lite-metadata.json"
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print()
    print(f"Metadata saved: {metadata_file}")
    print()
    
    # Compare with existing sources
    print("=" * 70)
    print("COMPARISON WITH EXISTING SOURCES")
    print("=" * 70)
    print()
    
    # ip66.mmdb result
    print("1. ip66.mmdb (current primary):")
    print("   - Format: MMDB (Globio-Country-ASN)")
    print("   - Output: jp.dat (97.21 KB)")
    print("   - Status: ✓ Tested in V2RayNG, working")
    print()
    
    # Existing geoip.dat
    print("2. Existing geoip.dat (local):")
    print("   - Format: Xray GeoIP Protobuf")
    print("   - Size: 16 MB")
    print("   - JP CIDRs: 18,227")
    print("   - Status: ✓ Available for comparison")
    print()
    
    # MetaCubeX result
    print("3. MetaCubeX geoip-lite.dat (just downloaded):")
    print(f"   - Format: {metadata.get('format', 'unknown')}")
    print(f"   - Size: {file_size / 1024:.2f} KB")
    if has_jp and not error:
        print(f"   - JP CIDRs: {jp_cat['count']}")
        print("   - Status: ✓ Has JP category")
    else:
        print("   - Status: ⚠ Format inspection needed")
    print()
    
    print("=" * 70)
    print("RECOMMENDATION")
    print("=" * 70)
    print()
    
    if error:
        print("⚠ MetaCubeX geoip-lite.dat is NOT Xray-compatible format")
        print("⚠ Requires format conversion (may be sing-box/Mihomo format)")
        print()
        print("✓ KEEP current primary source: ip66.mmdb")
        print("  - Proven working in V2RayNG")
        print("  - Xray-compatible format")
        print("  - Japan IPv4 coverage verified")
        return 1
    elif has_jp:
        print("✓ MetaCubeX geoip-lite.dat is Xray-compatible")
        print(f"✓ Has JP category with {jp_cat['count']} CIDRs")
        print()
        print("NEXT STEPS:")
        print("1. Compare CIDR coverage between sources")
        print("2. Test MetaCubeX file in Xray-core")
        print("3. Decide: keep ip66.mmdb or switch to MetaCubeX")
        return 0
    else:
        print("⚠ MetaCubeX geoip-lite.dat readable but no JP category")
        print()
        print("✓ KEEP current primary source: ip66.mmdb")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
