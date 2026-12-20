#!/usr/bin/env python3
"""
Build geoip-jp-ipv4.dat (Union of 4 GeoIP sources, Japan JP only, IPv4 only)
for Xray-core / Exclave.

Sources combined:
1. GeoLite2-Country.mmdb      (extracted via v2ray/geoip geoip.exe, ipv4, jp)
2. openipdata-org-ip2geo.mmdb (extracted via v2ray/geoip geoip.exe, ipv4, jp)
3. MetaCubeX geoip-lite.dat   (JP entry, IPv4 only — IPv6 stripped)
4. xray-core_db/output/jp.dat (JP entry, IPv4 only — ip66.mmdb snapshot)
"""

import hashlib
import ipaddress
import json
import subprocess
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR.parent / "database"
OUTPUT_DIR = BASE_DIR / "output"
GEOIP_EXE = BASE_DIR / "geoip" / "geoip.exe"

GL2_MMDB = DB_DIR / "GeoLite2-Country.mmdb"
OID_MMDB = DB_DIR / "openipdata-org-ip2geo.mmdb"
MCX_DAT = BASE_DIR / "temp" / "geoip-lite.dat"
JP_DAT = OUTPUT_DIR / "jp.dat"

OUT_FILE = OUTPUT_DIR / "geoip-jp-ipv4.dat"
OUT_SHA = OUTPUT_DIR / "geoip-jp-ipv4.dat.sha256sum"


def read_varint(data: bytes, pos: int):
    val = 0
    shift = 0
    while True:
        b = data[pos]
        pos += 1
        val |= (b & 0x7F) << shift
        if not (b & 0x80):
            return val, pos
        shift += 7


def write_varint(value: int) -> bytes:
    out = bytearray()
    while True:
        b = value & 0x7F
        value >>= 7
        if value:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def decode_jp_ipv4_from_dat(dat_path: Path):
    """Parse V2Ray GeoIPList protobuf and return (ipv4_networks, ipv6_skipped)."""
    data = dat_path.read_bytes()
    pos = 0
    v4_nets = []
    v6_skipped = 0
    found_jp = False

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
        entry_v4 = []
        entry_v6 = 0

        while pos < end:
            t2, pos = read_varint(data, pos)
            fn2, wt2 = t2 >> 3, t2 & 0x7
            if fn2 == 1 and wt2 == 2:
                l2, pos = read_varint(data, pos)
                cc = data[pos : pos + l2].decode("utf-8", errors="strict")
                pos += l2
            elif fn2 == 2 and wt2 == 2:
                l2, pos = read_varint(data, pos)
                cend = pos + l2
                ipb = b""
                pref = 0
                while pos < cend:
                    t3, pos = read_varint(data, pos)
                    fn3, wt3 = t3 >> 3, t3 & 0x7
                    if fn3 == 1 and wt3 == 2:
                        l3, pos = read_varint(data, pos)
                        ipb = data[pos : pos + l3]
                        pos += l3
                    elif fn3 == 2 and wt3 == 0:
                        pref, pos = read_varint(data, pos)
                    elif wt3 == 2:
                        l3, pos = read_varint(data, pos)
                        pos += l3
                    elif wt3 == 0:
                        _, pos = read_varint(data, pos)
                if len(ipb) == 4:
                    entry_v4.append(
                        ipaddress.IPv4Network(
                            (ipaddress.IPv4Address(ipb), pref), strict=False
                        )
                    )
                elif len(ipb) == 16:
                    entry_v6 += 1
                else:
                    raise ValueError(
                        f"Unexpected IP byte length {len(ipb)} in {dat_path}"
                    )
            elif wt2 == 0:
                _, pos = read_varint(data, pos)
            elif wt2 == 2:
                l2, pos = read_varint(data, pos)
                pos += l2
            elif wt2 == 1:
                pos += 8
            elif wt2 == 5:
                pos += 4

        if cc and cc.upper() == "JP":
            found_jp = True
            v4_nets.extend(entry_v4)
            v6_skipped += entry_v6

    if not found_jp:
        raise ValueError(f"JP category not found in {dat_path}")
    return list(ipaddress.collapse_addresses(v4_nets)), v6_skipped


def extract_mmdb_jp_ipv4(mmdb_path: Path, tmp_dir: Path, name: str):
    out_name = f"{name}.dat"
    cfg_path = tmp_dir / f"{name}.json"
    cfg = {
        "input": [
            {
                "type": "maxmindMMDB",
                "action": "add",
                "args": {
                    "uri": str(mmdb_path),
                    "wantedList": ["jp"],
                    "onlyIPType": "ipv4",
                },
            }
        ],
        "output": [
            {
                "type": "v2rayGeoIPDat",
                "action": "output",
                "args": {
                    "outputName": out_name,
                    "outputDir": str(tmp_dir),
                    "wantedList": ["jp"],
                },
            }
        ],
    }
    cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    res = subprocess.run(
        [str(GEOIP_EXE), "-c", str(cfg_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"geoip.exe failed for {mmdb_path}:\nstdout={res.stdout}\nstderr={res.stderr}"
        )
    return decode_jp_ipv4_from_dat(tmp_dir / out_name)


def encode_geoip_dat(networks, country_code: str = "JP") -> bytes:
    """Encode a single GeoIP entry (IPv4-only CIDRs) into GeoIPList protobuf."""
    geoip_msg = bytearray()

    cc_bytes = country_code.upper().encode("utf-8")
    geoip_msg.extend(write_varint((1 << 3) | 2))
    geoip_msg.extend(write_varint(len(cc_bytes)))
    geoip_msg.extend(cc_bytes)

    for net in networks:
        if net.version != 4:
            raise ValueError(f"Refusing non-IPv4 network: {net}")
        ip_bytes = net.network_address.packed
        if len(ip_bytes) != 4:
            raise ValueError(f"Expected 4 IPv4 bytes, got {len(ip_bytes)}")

        cidr_msg = bytearray()
        # Field 1: ip (bytes)
        cidr_msg.extend(write_varint((1 << 3) | 2))
        cidr_msg.extend(write_varint(4))
        cidr_msg.extend(ip_bytes)
        # Field 2: prefix (uint32 varint)
        cidr_msg.extend(write_varint((2 << 3) | 0))
        cidr_msg.extend(write_varint(net.prefixlen))

        geoip_msg.extend(write_varint((2 << 3) | 2))
        geoip_msg.extend(write_varint(len(cidr_msg)))
        geoip_msg.extend(cidr_msg)

    # Outer GeoIPList: repeated GeoIP entry = 1
    out = bytearray()
    out.extend(write_varint((1 << 3) | 2))
    out.extend(write_varint(len(geoip_msg)))
    out.extend(geoip_msg)
    return bytes(out)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def main() -> int:
    for req in (GEOIP_EXE, GL2_MMDB, OID_MMDB, MCX_DAT, JP_DAT):
        if not req.exists():
            print(f"[ERROR] Missing required input: {req}", file=sys.stderr)
            return 1

    all_nets = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)

        sources = [
            ("GeoLite2-Country.mmdb", lambda: extract_mmdb_jp_ipv4(GL2_MMDB, tmp_dir, "gl2_jp_v4")),
            ("openipdata-org-ip2geo.mmdb", lambda: extract_mmdb_jp_ipv4(OID_MMDB, tmp_dir, "oid_jp_v4")),
            ("MetaCubeX geoip-lite.dat", lambda: decode_jp_ipv4_from_dat(MCX_DAT)),
            ("jp.dat (ip66.mmdb)", lambda: decode_jp_ipv4_from_dat(JP_DAT)),
        ]

        for label, loader in sources:
            nets, v6_skip = loader()
            ips = sum(n.num_addresses for n in nets)
            print(f"[SRC] {label:28s} | IPv4={len(nets):>6,} CIDRs ({ips:>11,} IPs) | IPv6 skipped={v6_skip}")
            all_nets.extend(nets)

    union_nets = list(ipaddress.collapse_addresses(all_nets))
    total_ips = sum(n.num_addresses for n in union_nets)
    print(f"\n[UNION] Collapsed JP IPv4-only: {len(union_nets):,} CIDRs | {total_ips:,} IPs | 0 IPv6")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    blob = encode_geoip_dat(union_nets, country_code="JP")
    OUT_FILE.write_bytes(blob)

    digest = sha256_file(OUT_FILE)
    OUT_SHA.write_text(f"{digest}  {OUT_FILE.name}\n", encoding="utf-8")

    print(f"[OUT]   {OUT_FILE} ({len(blob):,} bytes / {len(blob)/1024:.2f} KB)")
    print(f"[SHA]   {digest}")
    print(f"[SUM]   {OUT_SHA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
