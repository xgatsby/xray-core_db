# Japan GeoIP & Geosite Database untuk Xray-core

Database GeoIP dan Geosite khusus Jepang yang dibangun dari sumber URL/GitHub untuk digunakan di Xray-core/V2RayNG.

## 🎯 Output Files

- **geoip.dat** (44.67 KB) - Japan IPv4 only, 3,797 CIDRs
- **geosite.dat** (9.56 KB) - Categories: `jp` dan `geo-jp`

## 📦 Sources (All from URL/GitHub)

### GeoIP
1. **Primary**: [MetaCubeX meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) - `geoip-lite.dat`
2. **Comparison**: [Loyalsoldier geoip](https://github.com/Loyalsoldier/geoip) - `jp.dat`
3. **Comparison**: [V2Fly geoip](https://github.com/v2fly/geoip) - `geoip.dat`

### Geosite
1. **jp category**: [V2Fly domain-list-community](https://github.com/v2fly/domain-list-community)
2. **geo-jp category**: [Team CloudChaser domain-db](https://github.com/Team-CloudChaser/domain-db)

## 🚀 Usage

### Quick Start - Android V2RayNG

**Download database dari GitHub raw URL:**

```
https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/geoip.dat
https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/geosite.dat
```

**Setup di V2RayNG:**
1. Settings → Geo asset files
2. Geo IP file → Download from URL → paste URL geoip.dat
3. Geo Site file → Download from URL → paste URL geosite.dat

**Routing rules:**
- Domain: `ext:geosite.dat:jp`, `ext:geosite.dat:geo-jp`
- IP: `ext:geoip.dat:jp`

See [README_ANDROID.md](README_ANDROID.md) for detailed guide.

## 🔧 Build from Source

### Prerequisites
- Python 3.8+
- Git
- Go 1.19+ (for geosite compilation)

### Build Pipeline

```bash
# Clone repository
git clone https://github.com/xgatsby/xray-core_db.git
cd xray-core_db

# Install Python dependencies
pip install -r requirements.txt

# Run complete build pipeline (downloads all sources from URLs)
python scripts/build_all_from_urls.py
```

Output files will be in `output/` directory:
- `geoip.dat` - GeoIP database
- `geosite.dat` - Geosite database
- `*.sha256sum` - Checksums

### Individual Builds

**GeoIP only:**
```bash
python scripts/download_metacubex.py
python scripts/build_geoip_from_metacubex.py
```

**Geosite only:**
```bash
python scripts/build_geosite.py
```

## 📊 Database Details

### GeoIP (geoip.dat)
- **Source**: MetaCubeX geoip-lite.dat
- **Category**: `jp`
- **CIDRs**: 3,797 Japan IPv4 ranges
- **Size**: 44.67 KB
- **Format**: Xray-core protobuf
- **SHA256**: `81F58BF3724274A124D4A4C4DE38ED7961668D921CA4CEEB18D7E7F287CA58C0`

### Geosite (geosite.dat)
- **Sources**: V2Fly domain-list-community + CloudChaser domain-db
- **Categories**: 
  - `jp`: General Japanese services (banking, e-commerce, social, media)
  - `geo-jp`: Geo-restricted streaming services
- **Size**: 9.56 KB
- **Format**: Xray-core protobuf
- **SHA256**: `FDB53E81DCFAEB89F035552D7F8A8DF351CE62A9B0E022356F1D35CAD7E6450B`

### Coverage

**GeoIP (jp category):**
- All major Japan ISPs and networks
- Curated lightweight version
- IPv4 only

**Geosite (jp category):**
- category-bank-jp (Japanese banks)
- pixiv, dmm, rakuten (e-commerce)
- line, mixi (social media)
- niconico (video streaming)
- softbank (telecom)
- category-ntp-jp (NTP servers)

**Geosite (geo-jp category):**
- abema.tv, hulu.jp (geo-restricted streaming)
- Other geo-blocked Japanese services

## 🔄 Update Process

The build pipeline automatically downloads the latest versions from upstream sources:

1. **MetaCubeX geoip-lite.dat** - Downloaded from CDN
2. **V2Fly domain-list-community** - Git pull latest commit
3. **CloudChaser domain-db** - Git pull latest commit

Re-run `python scripts/build_all_from_urls.py` to rebuild with latest sources.

## 📁 Project Structure

```
xray-core_db/
├── output/              # Built database files
│   ├── geoip.dat
│   ├── geosite.dat
│   └── *.sha256sum
├── scripts/             # Build scripts
│   ├── build_all_from_urls.py      # Complete pipeline
│   ├── build_geoip_from_metacubex.py
│   ├── build_geosite.py
│   ├── download_metacubex.py
│   └── validate_*.py
├── config/              # Source configurations
│   └── sources.json
├── docs/                # Documentation
│   ├── ANDROID_USAGE.md
│   ├── BUILD_GEOIP.md
│   └── BUILD_GEOSITE.md
└── README.md
```

## 🎯 Charter Compliance

This project follows [xray-core_db-project-charter-v1.1.md](xray-core_db-project-charter-v1.1.md):

- ✅ Japan-only focus
- ✅ IPv4-only GeoIP
- ✅ All sources from URL/GitHub (no local MMDB dependency)
- ✅ MetaCubeX as primary GeoIP source
- ✅ V2Fly + CloudChaser for Geosite
- ✅ Xray-core compatible format
- ✅ Reproducible build process

See [xray-core_db-sources-v1.0.json](xray-core_db-sources-v1.0.json) for complete source specifications.

## 📝 License

Database sources have their own licenses:
- MetaCubeX meta-rules-dat: [License](https://github.com/MetaCubeX/meta-rules-dat/blob/master/LICENSE)
- V2Fly domain-list-community: [MIT](https://github.com/v2fly/domain-list-community/blob/master/LICENSE)
- CloudChaser domain-db: [License](https://github.com/Team-CloudChaser/domain-db/blob/main/LICENSE)

This project's build scripts: MIT License

## 🔗 Links

- **GitHub Repository**: https://github.com/xgatsby/xray-core_db
- **Raw Files**:
  - geoip.dat: https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/geoip.dat
  - geosite.dat: https://raw.githubusercontent.com/xgatsby/xray-core_db/main/output/geosite.dat

## 📞 Support

For issues or questions:
- Open an issue: https://github.com/xgatsby/xray-core_db/issues
- Check documentation: [docs/](docs/)

---

**Built with**: Python, Go, Git  
**Target**: Xray-core via V2RayNG  
**Region**: Japan (JP)  
**Version**: 1.1
