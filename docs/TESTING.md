# Testing Guide - Runtime Validation

## Overview

Kedua file database berhasil dibuild:
- ✅ `jp.dat` (GeoIP, 97.21 KB)
- ✅ `geosite.dat` (Geosite, 9.56 KB)

Runtime testing diperlukan untuk memastikan file valid di Xray-core/V2RayNG.

## Files Location

```
output/
├── jp.dat                 # GeoIP Jepang IPv4
├── jp.dat.sha256sum
├── geosite.dat            # Geosite (jp & geo-jp)
└── geosite.dat.sha256sum
```

## Testing Steps

### 1. Install Files

**V2RayNG:**
- Settings → Asset Management
- Upload custom jp.dat dan geosite.dat

**Xray-core:**
- Copy ke assets directory
- Restart service

### 2. Configure Routing

```json
{
  "routing": {
    "rules": [
      {
        "type": "field",
        "ip": ["ext:jp.dat:jp"],
        "outboundTag": "JP_DIRECT"
      },
      {
        "type": "field",
        "domain": ["geosite:jp"],
        "outboundTag": "JP_GENERAL"
      },
      {
        "type": "field",
        "domain": ["geosite:geo-jp"],
        "outboundTag": "JP_GEOBLOCKED"
      }
    ]
  }
}
```

### 3. Test Cases

#### GeoIP (jp.dat)

**Should Match:**
- 133.237.0.1 (Japan)
- 210.165.0.1 (Japan)

**Should NOT Match:**
- 8.8.8.8 (USA)
- 1.1.1.1 (Global)

#### Geosite jp

**Should Match:**
- www.rakuten.co.jp
- www.line.me
- pixiv.net
- www.mizuhobank.co.jp

**Should NOT Match:**
- www.google.com
- www.amazon.com

#### Geosite geo-jp

**Should Match:**
- abema.tv
- hulu.jp
- location.nhk.or.jp

**Should NOT Match:**
- netflix.com
- youtube.com

### 4. Verification

**Method 1:** Check Xray access logs

```json
{
  "log": {
    "access": "access.log",
    "loglevel": "info"
  }
}
```

**Method 2:** Browser DevTools Network tab

**Method 3:** Test dengan curl
```bash
curl -v https://www.rakuten.co.jp
curl -v https://abema.tv
```

## Expected Results

| Test | Input | Expected Outbound |
|------|-------|-------------------|
| GeoIP | 133.237.0.1 | JP_DIRECT |
| GeoIP | 8.8.8.8 | (not matched) |
| Geosite jp | rakuten.co.jp | JP_GENERAL |
| Geosite geo-jp | abema.tv | JP_GEOBLOCKED |

## Troubleshooting

**File not loaded:**
- Check assets directory path
- Check file permissions
- Restart Xray-core

**Rules not matching:**
- Verify config JSON syntax
- Check domainStrategy setting
- Verify outbound tags exist

**IPv6 traffic:**
- jp.dat only contains IPv4
- Disable IPv6 or add fallback rule

## Post-Testing

Setelah testing sukses:
1. ✅ Confirm files valid
2. ✅ Ready for personal use
3. Consider automation for updates (optional)

---

**Testing Required:** Yes  
**Last Updated:** 2026-12-15
