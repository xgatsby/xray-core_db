# Quick Start - Android V2RayNG

## GitHub Raw URLs (Ready to Use)

```
https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/jp.dat
https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/geosite.dat
```

## Setup di V2RayNG Android

### 1. Download GeoIP & Geosite

**V2RayNG → ☰ Menu → Settings → Geo asset files**

- **Geo IP file**: Download from URL
  ```
  https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/jp.dat
  ```

- **Geo Site file**: Download from URL
  ```
  https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/geosite.dat
  ```

### 2. Configure Routing Rules

Tambahkan routing rules di config V2RayNG:

**Domain-based routing:**
```json
{
  "type": "field",
  "domain": ["ext:geosite.dat:jp", "ext:geosite.dat:geo-jp"],
  "outboundTag": "vlessreality-JP"
}
```

**IP-based routing:**
```json
{
  "type": "field",
  "ip": ["ext:jp.dat:jp"],
  "outboundTag": "vlessreality-JP"
}
```

### 3. Test

**Domain test:**
- rakuten.co.jp
- pixiv.net
- abema.tv
- dmm.com

**IP test:**
- 133.237.0.1
- 210.165.0.1

## Full Documentation

Lihat [ANDROID_USAGE.md](docs/ANDROID_USAGE.md) untuk panduan lengkap.

## Database Info

- **jp.dat**: 97.21 KB - Japan IPv4 ranges
- **geosite.dat**: 9.56 KB - Japan domains (jp + geo-jp categories)

## Update

V2RayNG → Settings → Geo asset files → **Update geo files**
