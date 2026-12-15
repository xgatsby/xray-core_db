# Sumber Database yang Terverifikasi

Dokumen ini mencatat sumber database yang telah diinspeksi dan terbukti valid untuk proyek ini.

## Status Inspeksi

**Tanggal inspeksi terakhir:** 2026-12-15  
**Lokasi database:** `D:\Geoip&Geosites Database\database`

---

## GeoIP Sources

### ✅ ip66.mmdb

**Status:** VALID - Dapat digunakan sebagai sumber GeoIP

**Detail:**
- **Format:** MaxMind DB (MMDB)
- **Database Type:** Globio-Country-ASN
- **Build Epoch:** 1797216132
- **IP Version Support:** IPv6 (tapi kita ekstrak IPv4 saja)
- **Record Size:** 28 bytes
- **Size:** 105.89 MB
- **Last Modified:** 2026-12-14

**Verifikasi JP Data:**
- ✅ Berhasil query test IP Jepang: 133.237.0.1
- ✅ Country code: JP
- ✅ Record structure lengkap dengan continent, country, registered_country, RIR (apnic)

**Field yang tersedia:**
```json
{
  "anonymous_ip": {...},
  "continent": {"code": "AS", "names": {"en": "Asia"}},
  "country": {"iso_code": "JP", "names": {"en": "Japan"}},
  "registered_country": {"iso_code": "JP", "names": {"en": "Japan"}},
  "rir": "apnic"
}
```

**Rekomendasi penggunaan:**
- Gunakan field `country.iso_code` untuk filter JP
- Ekstrak IPv4 ranges saja (skip IPv6)
- Filter: `iso_code == 'JP'`

---

## Geosite Sources

**Status:** Belum ada file lokal

**Sumber yang akan digunakan:**
1. **V2Fly Domain List Community** - kategori untuk `jp`
2. **Team CloudChaser domain-db** - `source/geo-jp` untuk kategori `geo-jp`

**Action required:**
- Download/clone sumber Geosite sebelum build Geosite
- Dokumentasi akan diupdate setelah sumber Geosite tersedia

---

## Notes

- Inspection dilakukan dengan script `scripts/inspect_database.py`
- Laporan lengkap tersedia di `logs/inspection_report.txt`
- File MMDB tidak di-commit ke Git (ukuran besar, lisensi mungkin tidak izinkan redistribusi)
