# Build GeoIP - Tahap 2 Documentation

## Overview

Tahap 2 berhasil menghasilkan file `jp.dat` yang berisi database GeoIP Jepang IPv4.

## Build Information

**Date:** 2026-12-15  
**Tool:** v2ray/geoip (official V2Ray GeoIP builder)  
**Source:** ip66.mmdb (Globio-Country-ASN)  
**Output:** jp.dat  

## Build Process

### 1. Prerequisites Installed

- **Go:** go1.27.5 windows/amd64
- **v2ray/geoip tool:** Installed via `go install -v github.com/v2fly/geoip@latest`

### 2. Configuration

Input configuration for v2ray/geoip tool:

```json
{
  "input": [
    {
      "type": "maxmindMMDB",
      "action": "add",
      "args": {
        "uri": "D:\\Geoip&Geosites Database\\database\\ip66.mmdb",
        "wantedList": ["jp"],
        "onlyIPType": "ipv4"
      }
    }
  ],
  "output": [
    {
      "type": "v2rayGeoIPDat",
      "action": "output",
      "args": {
        "outputName": "jp.dat",
        "outputDir": "D:\\Geoip&Geosites Database\\xray-core_db\\output",
        "wantedList": ["jp"]
      }
    }
  ]
}
```

### 3. Extraction Details

- **Filtered by:** Country code `JP`
- **IP Type:** IPv4 only (IPv6 excluded)
- **Category:** `jp`

### 4. Build Result

✅ **Build successful**

```
Output file: D:\Geoip&Geosites Database\xray-core_db\output\jp.dat
Size: 97.21 KB (99,548 bytes)
SHA256: 272AF81D84F34A024D9C1EE4B1571B97EB3451FB308A410CFC75E044B3B154D5
```

## Validation

### Basic Validation ✅

- File exists and readable
- Protobuf format detected (first bytes: `0ad889060a024a50...`)
- Reasonable file size for GeoIP data
- SHA256 checksum generated

### Next: Runtime Validation

**⚠️ IMPORTANT:** Basic file validation passed, but complete validation requires testing with Xray-core.

## Usage in Xray-core

### Configuration Example

```json
{
  "routing": {
    "rules": [
      {
        "type": "field",
        "ip": ["ext:jp.dat:jp"],
        "outboundTag": "YOUR_OUTBOUND"
      }
    ]
  }
}
```

### Installation Steps

1. Copy `jp.dat` to Xray-core assets directory
2. Update routing configuration to reference `ext:jp.dat:jp`
3. Restart Xray-core/V2RayNG
4. Test with known Japanese IP addresses

### Test Cases

Recommended test IPs (known JP):
- `133.237.0.1` - Japan
- `210.165.0.1` - Japan
- `203.0.113.1` - Should NOT match (documentation range)

## Scripts

### Build

```bash
python scripts/build_geoip.py
```

### Validate

```bash
python scripts/validate_geoip.py
```

## Files Generated

```
output/
├── jp.dat              # GeoIP database file
└── jp.dat.sha256sum    # Checksum for integrity verification
```

## Logs

Build and validation logs are saved to:
```
logs/
├── build_geoip.log
└── validate_geoip.log
```

## Known Limitations

1. **Not tested with Xray-core yet** - Runtime validation required
2. **Category name:** File is named `jp.dat`, category inside is `jp`
3. **IPv4 only:** No IPv6 addresses included
4. **Source dependency:** Relies on ip66.mmdb accuracy

## Next Steps

1. **Test with Xray-core/V2RayNG** (manual step, requires user environment)
2. Verify routing works with real traffic
3. Document test results
4. If valid → Proceed to Tahap 3 (Build Geosite)

## Troubleshooting

### If build fails

Check:
- Go installed and in PATH: `go version`
- v2ray/geoip tool installed: `geoip -h`
- ip66.mmdb exists in `database/` directory
- Sufficient disk space in `output/` directory

### If validation fails

- Ensure build completed successfully
- Check log files in `logs/` directory
- Verify file permissions

---

**Status:** ✅ Tahap 2 Completed  
**Last Updated:** 2026-12-15
