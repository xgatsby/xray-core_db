# Struktur Folder xray-core_db

Struktur ini dirancang sederhana, mudah maintenance, dan mudah push ke GitHub.

```
xray-core_db/
├── README.md                 # Deskripsi proyek dan cara pakai
├── .gitignore                # Exclude build output dan file besar
│
├── config/                   # Konfigurasi sumber data
│   └── sources.json          # Daftar sumber GeoIP/Geosite yang dipakai
│
├── scripts/                  # Script untuk build dan inspeksi
│   ├── inspect_database.py   # Inspeksi database di folder database/
│   ├── build_geoip.py        # Build geoip.dat
│   └── build_geosite.py      # Build geosite.dat
│
├── output/                   # Hasil build (tidak di-commit)
│   ├── geoip.dat
│   ├── geosite.dat
│   └── checksums.txt
│
├── logs/                     # Log inspeksi dan build (tidak di-commit)
│   ├── inspection_report.txt
│   └── build_log.txt
│
└── docs/                     # Dokumentasi proyek
    ├── STRUCTURE.md          # Penjelasan struktur folder ini
    └── SOURCES.md            # Daftar sumber data yang proven working
```

## Prinsip Desain

**Sederhana:**
- Hanya 5 folder utama
- Fungsi setiap folder jelas dari namanya

**Mudah Maintenance:**
- Script terpisah per fungsi (inspect, build geoip, build geosite)
- Log dan output terpisah dari kode
- Config eksplisit di `config/`

**Mudah Push ke GitHub:**
- File besar (`.mmdb`, `.dat`) di-exclude via `.gitignore`
- Yang di-commit: kode, config, dokumentasi saja
- Build output via GitHub Releases, bukan di repo

**Tidak Ambisius:**
- Tidak ada folder `tests/`, `ci/`, `deploy/` dulu
- Tambahkan nanti kalau memang perlu
- Fokus: inspection → build → validation
