#!/usr/bin/env python3
"""
Convert Xray .dat files to sing-box .srs format using sing-box CLI.

This script:
1. Extracts IP ranges from geoip.dat (JP category)
2. Extracts domains from geosite.dat (jp and geo-jp categories)
3. Builds .srs rule-sets using sing-box rule-set compile command
"""

import hashlib
import ipaddress
import json
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
TOOLS_DIR = BASE_DIR / "tools" / "sing-box-1.14.10-windows-amd64"
SINGBOX_EXE = TOOLS_DIR / "sing-box.exe"

GEOIP_DAT = OUTPUT_DIR / "geoip.dat"
GEOSITE_DAT = OUTPUT_DIR / "geosite.dat"

OUT_GEOIP_SRS = OUTPUT_DIR / "geoip-jp.srs"
OUT_GEOSITE_JP_SRS = OUTPUT_DIR / "geosite-jp.srs"
OUT_GEOSITE_GEOJP_SRS = OUTPUT_DIR / "geosite-geo-jp.srs"


def read_varint(data: bytes, pos: int):
    """Read protobuf varint."""
    val = 0
    shift = 0
    while True:
        b = data[pos]
        pos += 1
        val |= (b & 0x7F) << shift
        if not (b & 0x80):
            return val, pos
        shift += 7


def extract_jp_cidrs_from_dat(dat_path: Path):
    """Extract JP IPv4 CIDRs from geoip.dat protobuf."""
    print(f"[INFO] Extracting JP CIDRs from {dat_path.name}...")
    data = dat_path.read_bytes()
    pos = 0
    cidrs = []

    while pos < len(data):
        tag, pos = read_varint(data, pos)
        fn, wt = tag >> 3, tag & 0x7
        
        if fn != 1 or wt != 2:
            if wt == 0:
                _, pos = read_varint(data, pos)
            elif wt == 1:
                pos += 8
            elif wt == 2:
                ln, pos = read_varint(data, pos)
                pos += ln
            elif wt == 5:
                pos += 4
            continue

        ln, pos = read_varint(data, pos)
        end = pos + ln
        cc = None
        entry_cidrs = []

        while pos < end:
            t2, pos = read_varint(data, pos)
            fn2, wt2 = t2 >> 3, t2 & 0x7
            
            if fn2 == 1 and wt2 == 2:  # country_code
                l2, pos = read_varint(data, pos)
                cc = data[pos : pos + l2].decode("utf-8", errors="strict").upper()
                pos += l2
            elif fn2 == 2 and wt2 == 2:  # cidr
                l2, pos = read_varint(data, pos)
                cend = pos + l2
                ipb = b""
                pref = 0
                
                while pos < cend:
                    t3, pos = read_varint(data, pos)
                    fn3, wt3 = t3 >> 3, t3 & 0x7
                    if fn3 == 1 and wt3 == 2:  # ip
                        l3, pos = read_varint(data, pos)
                        ipb = data[pos : pos + l3]
                        pos += l3
                    elif fn3 == 2 and wt3 == 0:  # prefix
                        pref, pos = read_varint(data, pos)
                    else:
                        if wt3 == 0:
                            _, pos = read_varint(data, pos)
                        elif wt3 == 2:
                            l3, pos = read_varint(data, pos)
                            pos += l3
                
                if ipb and pref:
                    if len(ipb) == 4:  # IPv4
                        entry_cidrs.append(f"{ipaddress.IPv4Address(ipb)}/{pref}")
            else:
                if wt2 == 0:
                    _, pos = read_varint(data, pos)
                elif wt2 == 2:
                    l2, pos = read_varint(data, pos)
                    pos += l2

        if cc == "JP":
            cidrs.extend(entry_cidrs)

    print(f"[OK] Extracted {len(cidrs)} JP IPv4 CIDRs")
    return cidrs


def extract_domains_from_geosite(dat_path: Path, category: str):
    """Extract domains from geosite.dat for a specific category."""
    print(f"[INFO] Extracting '{category}' domains from {dat_path.name}...")
    data = dat_path.read_bytes()
    pos = 0
    domains = []

    while pos < len(data):
        tag, pos = read_varint(data, pos)
        fn, wt = tag >> 3, tag & 0x7
        
        if fn != 1 or wt != 2:
            if wt == 0:
                _, pos = read_varint(data, pos)
            elif wt == 1:
                pos += 8
            elif wt == 2:
                ln, pos = read_varint(data, pos)
                pos += ln
            elif wt == 5:
                pos += 4
            continue

        ln, pos = read_varint(data, pos)
        end = pos + ln
        cat = None
        entry_domains = []

        while pos < end:
            t2, pos = read_varint(data, pos)
            fn2, wt2 = t2 >> 3, t2 & 0x7
            
            if fn2 == 1 and wt2 == 2:  # tag (category name)
                l2, pos = read_varint(data, pos)
                cat = data[pos : pos + l2].decode("utf-8", errors="strict").lower()
                pos += l2
            elif fn2 == 2 and wt2 == 2:  # domain
                l2, pos = read_varint(data, pos)
                dend = pos + l2
                dtype = 0
                dval = ""
                
                while pos < dend:
                    t3, pos = read_varint(data, pos)
                    fn3, wt3 = t3 >> 3, t3 & 0x7
                    if fn3 == 1 and wt3 == 0:  # type
                        dtype, pos = read_varint(data, pos)
                    elif fn3 == 2 and wt3 == 2:  # value
                        l3, pos = read_varint(data, pos)
                        dval = data[pos : pos + l3].decode("utf-8", errors="strict")
                        pos += l3
                    else:
                        if wt3 == 0:
                            _, pos = read_varint(data, pos)
                        elif wt3 == 2:
                            l3, pos = read_varint(data, pos)
                            pos += l3
                
                if dval:
                    entry_domains.append(dval)
            else:
                if wt2 == 0:
                    _, pos = read_varint(data, pos)
                elif wt2 == 2:
                    l2, pos = read_varint(data, pos)
                    pos += l2

        if cat == category.lower():
            domains.extend(entry_domains)

    print(f"[OK] Extracted {len(domains)} domains for category '{category}'")
    return domains


def build_srs_ruleset(output_path: Path, ip_cidrs=None, domains=None):
    """Build sing-box .srs rule-set file."""
    print(f"[INFO] Building {output_path.name}...")
    
    # Create rule-set JSON
    ruleset = {
        "version": 2,
        "rules": []
    }
    
    if ip_cidrs:
        ruleset["rules"].append({
            "ip_cidr": ip_cidrs
        })
    
    if domains:
        ruleset["rules"].append({
            "domain_suffix": domains
        })
    
    # Write JSON to temp file
    json_path = output_path.with_suffix(".json")
    json_path.write_text(json.dumps(ruleset, indent=2, ensure_ascii=False))
    
    # Compile to .srs using sing-box
    cmd = [
        str(SINGBOX_EXE),
        "rule-set",
        "compile",
        str(json_path),
        "-o",
        str(output_path)
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[FAIL] sing-box compile failed: {result.stderr}")
        sys.exit(1)
    
    # Calculate SHA256
    sha256 = hashlib.sha256(output_path.read_bytes()).hexdigest().upper()
    sha_file = output_path.with_suffix(output_path.suffix + ".sha256sum")
    sha_file.write_text(f"{sha256}  {output_path.name}\n")
    
    size_kb = output_path.stat().st_size / 1024
    print(f"[OK] {output_path.name} ({size_kb:.2f} KB)")
    print(f"[SHA] {sha256}")
    
    # Clean up JSON
    json_path.unlink()
    
    return sha256


def main():
    print("=" * 70)
    print("Build sing-box .srs rule-sets from Xray .dat files")
    print("=" * 70)
    
    # Check sing-box
    if not SINGBOX_EXE.exists():
        print(f"[FAIL] sing-box not found at {SINGBOX_EXE}")
        sys.exit(1)
    
    # Extract data from .dat files
    jp_cidrs = extract_jp_cidrs_from_dat(GEOIP_DAT)
    jp_domains = extract_domains_from_geosite(GEOSITE_DAT, "jp")
    geojp_domains = extract_domains_from_geosite(GEOSITE_DAT, "geo-jp")
    
    print("\n" + "=" * 70)
    print("Building .srs rule-sets...")
    print("=" * 70)
    
    # Build .srs files
    build_srs_ruleset(OUT_GEOIP_SRS, ip_cidrs=jp_cidrs)
    build_srs_ruleset(OUT_GEOSITE_JP_SRS, domains=jp_domains)
    build_srs_ruleset(OUT_GEOSITE_GEOJP_SRS, domains=geojp_domains)
    
    print("\n" + "=" * 70)
    print("[DONE] All .srs rule-sets built successfully")
    print("=" * 70)
    print(f"\nOutput files:")
    print(f"  - {OUT_GEOIP_SRS}")
    print(f"  - {OUT_GEOSITE_JP_SRS}")
    print(f"  - {OUT_GEOSITE_GEOJP_SRS}")
    print(f"\nGitHub Raw URLs (after push):")
    print(f"  - https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/{OUT_GEOIP_SRS.name}")
    print(f"  - https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/{OUT_GEOSITE_JP_SRS.name}")
    print(f"  - https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/{OUT_GEOSITE_GEOJP_SRS.name}")


if __name__ == "__main__":
    main()
