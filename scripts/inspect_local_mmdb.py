#!/usr/bin/env python3
"""
Inspect local MMDB files for Japan IPv4 coverage
Focus on Japan-only, IPv4-only extraction
"""

import maxminddb
import ipaddress
from pathlib import Path

def inspect_mmdb(mmdb_path):
    """Inspect MMDB file for Japan data"""
    print("=" * 70)
    print(f"FILE: {mmdb_path.name}")
    print("=" * 70)
    
    file_size = mmdb_path.stat().st_size
    print(f"Size: {file_size:,} bytes ({file_size / (1024*1024):.2f} MB)")
    print()
    
    try:
        with maxminddb.open_database(str(mmdb_path)) as reader:
            metadata = reader.metadata()
            
            print("METADATA:")
            print(f"  Database type: {metadata.database_type}")
            print(f"  Build epoch: {metadata.build_epoch}")
            print(f"  Binary format: {metadata.binary_format_major_version}.{metadata.binary_format_minor_version}")
            print(f"  IP version: {metadata.ip_version}")
            print(f"  Node count: {metadata.node_count:,}")
            print(f"  Record size: {metadata.record_size}")
            print()
            
            # Test IPs
            test_ips = {
                "133.237.0.1": "Japan (NTT)",
                "210.165.0.1": "Japan (KDDI)",
                "8.8.8.8": "US (Google)",
                "1.1.1.1": "Australia (Cloudflare)"
            }
            
            print("SAMPLE LOOKUPS:")
            japan_found = False
            
            for ip, description in test_ips.items():
                try:
                    result = reader.get(ip)
                    if result:
                        # Try to find country code
                        country_code = None
                        
                        # Different MMDB have different schemas
                        if 'country' in result:
                            country_code = result['country'].get('iso_code')
                        elif 'registered_country' in result:
                            country_code = result['registered_country'].get('iso_code')
                        
                        status = "JP" if country_code == "JP" else country_code
                        print(f"  {ip:15} ({description:20}) -> {status}")
                        
                        if country_code == "JP":
                            japan_found = True
                    else:
                        print(f"  {ip:15} ({description:20}) -> NOT FOUND")
                except Exception as e:
                    print(f"  {ip:15} ({description:20}) -> ERROR: {e}")
            
            print()
            if japan_found:
                print("[OK] Contains Japan (JP) data")
            else:
                print("[WARN] No Japan data found in test IPs")
            
            print()
            
            # Estimate IPv4 vs IPv6
            print("IP VERSION COVERAGE:")
            ipv4_test = reader.get("1.0.0.0")
            ipv6_test = reader.get("2001:4860:4860::8888")
            
            print(f"  IPv4 coverage: {'[OK] YES' if ipv4_test is not None else '[WARN] NO or EMPTY'}")
            print(f"  IPv6 coverage: {'[INFO] YES' if ipv6_test is not None else '[OK] NO'}")
            
            if ipv6_test is not None:
                print("  [INFO] Database contains IPv6 data (will be filtered out)")
            
            return {
                'success': True,
                'database_type': metadata.database_type,
                'has_japan': japan_found,
                'has_ipv4': ipv4_test is not None,
                'has_ipv6': ipv6_test is not None,
                'node_count': metadata.node_count
            }
            
    except Exception as e:
        print(f"[FAIL] Error reading MMDB: {e}")
        return {'success': False, 'error': str(e)}

def main():
    database_dir = Path("D:/Geoip&Geosites Database/database")
    
    print("=" * 70)
    print("LOCAL MMDB INSPECTION FOR JAPAN IPv4 GEOIP")
    print("=" * 70)
    print()
    print("Target: Japan-only, IPv4-only GeoIP for Xray-core")
    print()
    
    # MMDB files to inspect
    mmdb_files = [
        "GeoLite2-Country.mmdb",
        "GeoLite2-City.mmdb",
        "openipdata-org-ip2geo.mmdb"
    ]
    
    results = {}
    
    for filename in mmdb_files:
        filepath = database_dir / filename
        
        if filepath.exists():
            result = inspect_mmdb(filepath)
            results[filename] = result
            print()
        else:
            print(f"[SKIP] File not found: {filename}")
            print()
    
    # Recommendation
    print("=" * 70)
    print("RECOMMENDATION FOR JAPAN IPv4 GEOIP")
    print("=" * 70)
    print()
    
    # Find best source
    best = None
    
    if results.get("GeoLite2-Country.mmdb", {}).get('success'):
        best = "GeoLite2-Country.mmdb"
        reason = "Country-level database, perfect for Japan-only routing"
    elif results.get("openipdata-org-ip2geo.mmdb", {}).get('success'):
        best = "openipdata-org-ip2geo.mmdb"
        reason = "Alternative geo database"
    elif results.get("GeoLite2-City.mmdb", {}).get('success'):
        best = "GeoLite2-City.mmdb"
        reason = "City-level database (overkill but usable)"
    
    if best:
        print(f"PRIMARY SOURCE: {best}")
        print(f"REASON: {reason}")
        print()
        print("EXTRACTION PLAN:")
        print("  1. Read MMDB with maxminddb library")
        print("  2. Iterate all networks in database")
        print("  3. Filter: country == 'JP' AND IPv4 only")
        print("  4. Convert to Xray-core GeoIP protobuf format")
        print("  5. Output: geoip.dat (category: jp)")
        print()
        
        result = results[best]
        if result.get('has_ipv6'):
            print("[INFO] Source contains IPv6 data - will be filtered out")
        
        print()
        print("NEXT STEP:")
        print(f"  Run: python scripts/build_geoip_from_local.py --source {best}")
    else:
        print("[FAIL] No suitable MMDB found in database folder")
        print()
        print("FALLBACK:")
        print("  Continue using MetaCubeX from URL (current approach)")
    
    print()

if __name__ == "__main__":
    main()
