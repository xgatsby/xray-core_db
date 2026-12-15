# xray-core_db

GeoIP & Geosite Database untuk Xray-core - Japan Only, IPv4 Only

## Tujuan

Menghasilkan database GeoIP dan Geosite Jepang yang:
- ✅ Valid dan dapat dibaca Xray-core
- ✅ Berdampak signifikan di V2RayNG routing
- ✅ Ringan, terpelihara, dan mudah diupdate

## Output

Dua file runtime:
- `geoip.dat` - IPv4 addresses classified as Japan (kategori: `jp`)
- `geosite.dat` - Japanese domains (kategori: `jp` dan `geo-jp`)

## Status Proyek

**Current Phase:** Tahap 2 - Build GeoIP ✅

- ✅ Struktur folder dibuat
- ✅ Inspection script dibuat
- ✅ Database `ip66.mmdb` terverifikasi valid untuk GeoIP JP
- ✅ **GeoIP `jp.dat` berhasil dibuild** (97.21 KB, SHA256: 272AF81...)
- ⚠️  **Perlu testing di Xray-core/V2RayNG untuk validasi runtime**
- ⏳ Menunggu instruksi untuk lanjut Tahap 3: Build Geosite

## Struktur Folder

```
xray-core_db/
├── config/          # Konfigurasi sumber data
├── scripts/         # Script inspection dan build
├── output/          # Hasil build .dat (tidak di-commit)
├── logs/            # Laporan inspeksi (tidak di-commit)
└── docs/            # Dokumentasi
```

Detail lengkap: [docs/STRUCTURE.md](docs/STRUCTURE.md)

## Quick Start

### 1. Inspeksi Database

```bash
python scripts/inspect_database.py
```

Hasil: `logs/inspection_report.txt`

### 2. Review Sumber yang Valid

Lihat: [docs/SOURCES.md](docs/SOURCES.md)

### 2. Build GeoIP

```bash
python scripts/build_geoip.py
```

Output: `output/jp.dat`

### 3. Validate GeoIP

```bash
python scripts/validate_geoip.py
```

Hasil: Checksum dan basic validation

### 4. Build Geosite (Coming Soon)

```bash
python scripts/build_geosite.py  # Tahap 3
```

## Prinsip Proyek

- **Fokus hasil:** File `.dat` yang valid dan berdampak di Xray-core
- **Sederhana:** Proses minimal, dependensi minimal
- **Ketepatan > Kuantitas:** Data yang benar, bukan yang banyak
- **Sumber jelas:** Setiap input terverifikasi dan terdokumentasi
- **Tidak menebak:** Klasifikasi dari sumber terpercaya, bukan asumsi

## Requirements

- Python 3.7+
- `maxminddb` library untuk membaca MMDB: `pip install maxminddb`

## Repository

**Local:** `D:\Geoip&Geosites Database\xray-core_db`  
**Remote:** `https://github.com/xgatsby/xray-core_db`  
**Database:** `D:\Geoip&Geosites Database\database` (tidak di-commit)

## Dokumentasi

- [Struktur Folder](docs/STRUCTURE.md)
- [Sumber Database](docs/SOURCES.md)
- [Build GeoIP](docs/BUILD_GEOIP.md) ✅
- [Project Charter](xray-core_db-project-charter-v1.0.md) (jika ada di root)

---

**Last Updated:** 2026-12-15  
**Version:** 0.2.0 (Tahap 2 completed - GeoIP built)
