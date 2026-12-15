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

**Current Phase:** Tahap 3 - Build Geosite ✅

- ✅ Struktur folder dibuat
- ✅ Inspection script dibuat
- ✅ Database `ip66.mmdb` terverifikasi valid untuk GeoIP JP
- ✅ **GeoIP `jp.dat` berhasil dibuild** (97.21 KB)
- ✅ **Geosite `geosite.dat` berhasil dibuild** (9.56 KB, 2 kategori: jp & geo-jp)
- ⚠️  **Perlu testing di Xray-core/V2RayNG untuk validasi runtime kedua file**
- ⏳ Siap untuk testing & deployment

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

Output: `output/jp.dat` (97.21 KB)

### 3. Build Geosite

```bash
python scripts/build_geosite.py
```

Output: `output/geosite.dat` (9.56 KB)

### 4. Validate Files

```bash
python scripts/validate_geoip.py
python scripts/validate_geosite.py
```

Hasil: Checksums dan basic validation

### 5. Test dengan Xray-core (Manual)

Copy kedua file ke Xray-core assets directory dan configure routing.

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
- [Build Geosite](docs/BUILD_GEOSITE.md) ✅
- [Project Charter](xray-core_db-project-charter-v1.0.md) (jika ada di root)

---

**Last Updated:** 2026-12-15  
**Version:** 0.3.0 (Tahap 3 completed - Both GeoIP & Geosite built)
