#!/usr/bin/env python3
"""Database Inspection Script

Purpose: Inspect all files in database/ directory and report:
- File format (MMDB, plain text, JSON, etc.)
- Validity for GeoIP/Geosite extraction
- Metadata (vendor, version, date if available)
- Whether it contains Japan (JP) data

Output: logs/inspection_report.txt
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# Database directory (outside repository)
DATABASE_DIR = Path(r"D:\Geoip&Geosites Database\database")
LOG_DIR = Path(__file__).parent.parent / "logs"
REPORT_FILE = LOG_DIR / "inspection_report.txt"


def ensure_log_dir():
    """Create log directory if it doesn't exist"""
    LOG_DIR.mkdir(exist_ok=True)


def inspect_mmdb(filepath):
    """Inspect MaxMind DB format file"""
    result = {
        "format": "MMDB",
        "valid": False,
        "has_jp_data": False,
        "metadata": {},
        "notes": []
    }
    
    try:
        import maxminddb
        
        with maxminddb.open_database(str(filepath)) as reader:
            metadata = reader.metadata()
            result["metadata"] = {
                "database_type": metadata.database_type if hasattr(metadata, 'database_type') else "Unknown",
                "build_epoch": metadata.build_epoch if hasattr(metadata, 'build_epoch') else None,
                "ip_version": metadata.ip_version if hasattr(metadata, 'ip_version') else None,
                "record_size": metadata.record_size if hasattr(metadata, 'record_size') else None
            }
            
            result["valid"] = True
            result["notes"].append("MMDB structure valid")
            
            # Try to check for JP data with known test IPs
            test_ips = [
                "133.237.0.1",  # JP test IP
                "210.165.0.1",  # JP test IP
            ]
            
            jp_found = False
            for test_ip in test_ips:
                try:
                    record = reader.get(test_ip)
                    if record:
                        # Check various possible country field names
                        country_code = None
                        if isinstance(record, dict):
                            # Common field paths in GeoIP databases
                            if 'country' in record and 'iso_code' in record['country']:
                                country_code = record['country']['iso_code']
                            elif 'registered_country' in record and 'iso_code' in record['registered_country']:
                                country_code = record['registered_country']['iso_code']
                            elif 'iso_code' in record:
                                country_code = record['iso_code']
                            elif 'country_code' in record:
                                country_code = record['country_code']
                        
                        if country_code == 'JP':
                            jp_found = True
                            result["notes"].append(f"Found JP record for {test_ip}: {record}")
                            break
                except Exception as e:
                    result["notes"].append(f"Error checking {test_ip}: {str(e)}")
            
            result["has_jp_data"] = jp_found
            
            if not jp_found:
                result["notes"].append("WARNING: No JP records found in test IPs (doesn't mean no JP data exists)")
            
    except ImportError:
        result["notes"].append("ERROR: maxminddb library not installed")
        result["notes"].append("Install with: pip install maxminddb")
    except Exception as e:
        result["notes"].append(f"ERROR: {str(e)}")
        result["valid"] = False
    
    return result


def inspect_text_file(filepath):
    """Inspect plain text file (could be CIDR list, domain list, etc.)"""
    result = {
        "format": "Plain Text",
        "valid": False,
        "has_jp_data": "Unknown",
        "metadata": {},
        "notes": []
    }
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()[:100]  # Sample first 100 lines
            
        result["metadata"]["lines_sampled"] = len(lines)
        result["metadata"]["total_size_mb"] = filepath.stat().st_size / (1024 * 1024)
        
        # Heuristic detection
        if any('/' in line and line.strip().replace('.', '').replace('/', '').replace('\n', '').isdigit() for line in lines[:10]):
            result["notes"].append("Looks like CIDR list")
            result["valid"] = True
        elif any('.' in line and not '/' in line for line in lines[:10]):
            result["notes"].append("Looks like domain list or IP list")
            result["valid"] = True
        else:
            result["notes"].append("Format unclear from first 100 lines")
        
    except Exception as e:
        result["notes"].append(f"ERROR: {str(e)}")
    
    return result


def inspect_dat_file(filepath):
    """Inspect .dat file (could be Xray format, legacy format, etc.)"""
    result = {
        "format": "DAT Binary",
        "valid": "Unknown",
        "has_jp_data": "Unknown",
        "metadata": {},
        "notes": []
    }
    
    result["metadata"]["size_mb"] = filepath.stat().st_size / (1024 * 1024)
    result["notes"].append("Binary .dat file - format detection requires specific decoder")
    result["notes"].append("If this is Xray geoip.dat/geosite.dat, use v2ray-geodata tools to inspect")
    
    return result


def inspect_json_file(filepath):
    """Inspect JSON file"""
    result = {
        "format": "JSON",
        "valid": False,
        "has_jp_data": "Unknown",
        "metadata": {},
        "notes": []
    }
    
    try:
        import json
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        result["valid"] = True
        result["notes"].append("Valid JSON structure")
        result["metadata"]["type"] = type(data).__name__
        
        if isinstance(data, list):
            result["metadata"]["entries"] = len(data)
        elif isinstance(data, dict):
            result["metadata"]["keys"] = list(data.keys())[:10]
        
    except Exception as e:
        result["notes"].append(f"ERROR: {str(e)}")
    
    return result


def inspect_file(filepath):
    """Main inspection dispatcher based on file extension"""
    suffix = filepath.suffix.lower()
    
    if suffix == '.mmdb':
        return inspect_mmdb(filepath)
    elif suffix in ['.txt', '.list', '.conf']:
        return inspect_text_file(filepath)
    elif suffix == '.dat':
        return inspect_dat_file(filepath)
    elif suffix == '.json':
        return inspect_json_file(filepath)
    else:
        return {
            "format": "Unknown",
            "valid": False,
            "has_jp_data": False,
            "metadata": {},
            "notes": [f"Unknown extension: {suffix}"]
        }


def generate_report():
    """Generate inspection report for all files in database directory"""
    ensure_log_dir()
    
    if not DATABASE_DIR.exists():
        return f"ERROR: Database directory not found: {DATABASE_DIR}"
    
    files = list(DATABASE_DIR.glob('*'))
    files = [f for f in files if f.is_file()]
    
    report_lines = []
    report_lines.append("=" * 80)
    report_lines.append("DATABASE INSPECTION REPORT")
    report_lines.append("=" * 80)
    report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append(f"Database directory: {DATABASE_DIR}")
    report_lines.append(f"Files found: {len(files)}")
    report_lines.append("=" * 80)
    report_lines.append("")
    
    valid_geoip_sources = []
    valid_geosite_sources = []
    
    for filepath in sorted(files):
        report_lines.append("-" * 80)
        report_lines.append(f"FILE: {filepath.name}")
        report_lines.append("-" * 80)
        report_lines.append(f"Size: {filepath.stat().st_size / (1024*1024):.2f} MB")
        report_lines.append(f"Modified: {datetime.fromtimestamp(filepath.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        result = inspect_file(filepath)
        
        report_lines.append(f"Format: {result['format']}")
        report_lines.append(f"Valid: {result['valid']}")
        report_lines.append(f"Has JP data: {result['has_jp_data']}")
        report_lines.append("")
        
        if result['metadata']:
            report_lines.append("Metadata:")
            for key, value in result['metadata'].items():
                report_lines.append(f"  {key}: {value}")
            report_lines.append("")
        
        if result['notes']:
            report_lines.append("Notes:")
            for note in result['notes']:
                report_lines.append(f"  - {note}")
            report_lines.append("")
        
        # Classify as potential source
        if result['valid'] and result['format'] == 'MMDB':
            if result['has_jp_data']:
                valid_geoip_sources.append(filepath.name)
                report_lines.append("✅ RECOMMENDATION: Can be used as GeoIP source")
            else:
                report_lines.append("⚠️  Valid MMDB but JP data not confirmed in test")
        elif result['valid'] and result['format'] in ['Plain Text', 'JSON']:
            report_lines.append("ℹ️  Valid format, needs manual review for Geosite use")
        else:
            report_lines.append("❌ Not suitable or format unknown")
        
        report_lines.append("")
    
    # Summary
    report_lines.append("=" * 80)
    report_lines.append("SUMMARY")
    report_lines.append("=" * 80)
    report_lines.append(f"Total files inspected: {len(files)}")
    report_lines.append(f"Valid GeoIP sources found: {len(valid_geoip_sources)}")
    report_lines.append("")
    
    if valid_geoip_sources:
        report_lines.append("Valid GeoIP sources:")
        for source in valid_geoip_sources:
            report_lines.append(f"  ✅ {source}")
    else:
        report_lines.append("⚠️  No valid GeoIP sources found with confirmed JP data")
        report_lines.append("   Action: Check if maxminddb library installed, or manually verify MMDB contents")
    
    report_lines.append("")
    report_lines.append("=" * 80)
    report_lines.append("Next steps:")
    report_lines.append("1. Review this report")
    report_lines.append("2. If valid sources found: proceed to build GeoIP")
    report_lines.append("3. If no valid sources: download appropriate MMDB from trusted source")
    report_lines.append("=" * 80)
    
    report_text = "\n".join(report_lines)
    
    # Write report
    with open(REPORT_FILE, 'w', encoding='utf-8') as f:
        f.write(report_text)
    
    return report_text


def main():
    """Main entry point"""
    print("Starting database inspection...")
    print(f"Database directory: {DATABASE_DIR}")
    print(f"Report will be saved to: {REPORT_FILE}")
    print("")
    
    try:
        report = generate_report()
        print(report)
        print("")
        print(f"✅ Report saved to: {REPORT_FILE}")
        return 0
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
