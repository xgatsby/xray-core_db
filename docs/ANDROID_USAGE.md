# Android Usage Guide - jp.dat dan geosite.dat untuk V2RayNG

## Overview

Panduan ini menjelaskan cara menggunakan `jp.dat` dan `geosite.dat` di **V2RayNG Android** menggunakan **GitHub raw URL**.

## Files yang Tersedia

1. **jp.dat** (97.21 KB)
   - GeoIP database Japan IPv4 only
   - Category: `jp`

2. **geosite.dat** (9.56 KB)
   - Geosite database Japan domains
   - Categories: `jp` dan `geo-jp`

## GitHub Raw URLs

### Production URLs (setelah push ke GitHub)

```
https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/jp.dat
https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/geosite.dat
```

## Cara Penggunaan di V2RayNG Android

### Step 1: Setup Remote GeoIP/Geosite di V2RayNG

1. Buka **V2RayNG** app di Android
2. Tap **☰** (menu hamburger) → **Settings**
3. Scroll ke bagian **Geo asset files**

#### Setup GeoIP (jp.dat)
4. Tap **Geo IP file**
5. Pilih **Download from URL**
6. Masukkan URL:
   ```
   https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/jp.dat
   ```
7. Tap **OK** untuk download

#### Setup Geosite (geosite.dat)
8. Tap **Geo Site file**
9. Pilih **Download from URL**
10. Masukkan URL:
    ```
    https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/geosite.dat
    ```
11. Tap **OK** untuk download

### Step 2: Import Config JSON

Config `vlessreality_with_custom_dat.json` sudah dikonfigurasi untuk menggunakan custom .dat files.

**Option A: Import dari GitHub (recommended)**

1. Upload config ke GitHub (private repo atau gist)
2. Copy raw URL
3. Di V2RayNG: **☰** → **Import config from URL**
4. Paste URL dan import

**Option B: Manual Copy**

1. Copy content dari `config/vlessreality_with_custom_dat.json`
2. Di V2RayNG: **+** → **Manual input [Vmess]**
3. Switch ke **VLESS Reality** mode
4. Paste dan configure manual

**Option C: Share via File**

1. Transfer file JSON ke Android via USB/cloud
2. Di V2RayNG: **☰** → **Import config from local file**
3. Pilih file JSON

### Step 3: Routing Rules

Config sudah include routing rules untuk:

#### Domain-based routing (geosite.dat)
```json
{
  "type": "field",
  "domain": ["ext:geosite.dat:jp", "ext:geosite.dat:geo-jp"],
  "outboundTag": "vlessreality-JP"
}
```

**Category jp** mencakup:
- Banking: category-bank-jp
- E-commerce: rakuten, dmm
- Social: line, mixi, pixiv
- Media: niconico
- Telecom: softbank
- NTP: category-ntp-jp

**Category geo-jp** mencakup:
- Geo-restricted streaming services (abema.tv, hulu.jp, dll)

#### IP-based routing (jp.dat)
```json
{
  "type": "field",
  "ip": ["ext:jp.dat:jp"],
  "outboundTag": "vlessreality-JP"
}
```

Semua IPv4 ranges Japan dari MaxMind GeoIP2.

## Testing

### Test Domains (geosite)
Akses domains berikut untuk verify routing:

**Category jp:**
- rakuten.co.jp (e-commerce)
- pixiv.net (social)
- niconico.jp (media)
- dmm.com (e-commerce)
- line.me (messaging)

**Category geo-jp:**
- abema.tv (streaming)
- hulu.jp (streaming)

### Test IPs (geoip)
Test dengan IPs Japan:
- 133.237.0.1
- 210.165.0.1
- 202.248.0.1

### Verifikasi Routing

1. **Enable logging** di V2RayNG:
   - Settings → Core settings → Log level → **Debug**

2. **Check logs**:
   - V2RayNG → **☰** → **Display log**
   - Cari routing decisions untuk domain/IP yang di-test

3. **Expected behavior**:
   - Japan domains → route via `vlessreality-JP`
   - Japan IPs → route via `vlessreality-JP`
   - Other traffic → route via default outbound

## Update Database

Untuk update jp.dat dan geosite.dat:

1. **Automatic update** (jika sudah setup remote URL):
   - V2RayNG → Settings → Geo asset files
   - Tap **Update geo files**

2. **Manual update**:
   - Download file baru dari GitHub raw URL
   - Replace file di internal storage V2RayNG

## Troubleshooting

### Error: "Failed to download geo file"
- Check internet connection
- Verify GitHub raw URL accessible
- Try manual download via browser

### Rules tidak bekerja
1. Enable **Debug** logging
2. Check log untuk routing decisions
3. Verify config JSON syntax
4. Restart V2RayNG

### File tidak ter-download
- Clear V2RayNG cache: Settings → Clear cache
- Re-download geo files
- Check storage permission

## Config Comparison

### Original Config (geoip-cdn-jp-mm-ph.dat)
❌ CDN-specific routing (Cloudflare, Cloudfront, Fastly)  
❌ Multi-country (JP, MM, PH)  
❌ Complex rules

### New Config (jp.dat + geosite.dat)
✅ General Japan IPv4 ranges  
✅ Japan-only focus  
✅ Domain-based + IP-based routing  
✅ Simple, maintainable rules  
✅ Personal consumption optimized

## Coverage

### GeoIP (jp.dat)
- **Source**: MaxMind GeoIP2 (ip66.mmdb)
- **Coverage**: Semua IPv4 ranges allocated to Japan
- **Size**: 97.21 KB
- **Category**: jp

### Geosite (geosite.dat)
- **Sources**: 
  - V2Fly domain-list-community
  - CloudChaser domain-db/source/geo-jp
- **Coverage**: 
  - Category jp: 9 services (banking, e-commerce, social, media, telecom, NTP)
  - Category geo-jp: Geo-restricted streaming
- **Size**: 9.56 KB
- **Categories**: jp, geo-jp

## GitHub Repository

Project repository:  
https://github.com/xgatsby/xray-core_db

Raw files:
- jp.dat: https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/jp.dat
- geosite.dat: https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/geosite.dat

## Notes

- Database ini untuk **konsumsi pribadi**, bukan publik
- IPv4 only (sesuai project charter)
- Japan only (sesuai project charter)
- Built dengan prinsip: precision over volume, no guessing, simple/rational approach
- Config sudah menggunakan credentials kamu (xxxgatsby.dpdns.org)

## Support

Untuk issue atau update, check GitHub repository:  
https://github.com/xgatsby/xray-core_db/issues
