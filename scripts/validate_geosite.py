#!/usr/bin/env python3
"""
Geosite Validator Script

Purpose: Validate that geosite.dat contains correct data
- Check file exists and readable
- Verify it contains 'jp' and 'geo-jp' categories
- Basic structure validation

This is a basic validation. Full validation requires testing with Xray-core.
"""

import sys
import hashlib
from pathlib import Path
from datetime import datetime

# Paths
BASE_DIR = Path(__file__).parent.parent
OUTPUT_DIR = BASE_DIR / "output"
LOG_FILE = BASE_DIR / "logs" / "validate_geosite.log"

def log(message):
    """Log message to console and file"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_msg = f"[{timestamp}] {message}"
    print(log_msg)
    
    LOG_FILE.parent.mkdir(exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_msg + "\n")

def calculate_sha256(filepath):
    """Calculate SHA256 hash of file"""
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest().upper()

def validate_file_exists(filepath):
    """Check if file exists"""
    if filepath.exists():
        size_kb = filepath.stat().st_size / 1024
        log(f"✅ File exists: {filepath}")
        log(f"   Size: {size_kb:.2f} KB")
        return True
    else:
        log(f"❌ File not found: {filepath}")
        return False

def validate_file_readable(filepath):
    """Check if file is readable"""
    try:
        with open(filepath, 'rb') as f:
            # Read first few bytes
            header = f.read(100)
            if len(header) > 0:
                log(f"✅ File is readable")
                log(f"   First 20 bytes (hex): {header[:20].hex()}")
                return True
            else:
                log(f"❌ File is empty")
                return False
    except Exception as e:
        log(f"❌ Cannot read file: {e}")
        return False

def validate_basic_structure(filepath):
    """Basic validation of file structure"""
    try:
        with open(filepath, 'rb') as f:
            content = f.read()
            
        # Check if it looks like protobuf data
        if len(content) < 10:
            log("❌ File too small to be valid geosite.dat")
            return False
        
        log("✅ File has reasonable size for geosite data")
        log(f"   Total bytes: {len(content)}")
        
        # Try to find category markers (very basic check)
        # Protobuf strings are prefixed with length byte
        # Look for "jp" and "geo-jp" strings
        if b'jp' in content:
            log("✅ Found 'jp' marker in file")
        else:
            log("⚠️  'jp' marker not clearly visible (may be encoded)")
        
        if b'geo-jp' in content:
            log("✅ Found 'geo-jp' marker in file")
        else:
            log("⚠️  'geo-jp' marker not clearly visible (may be encoded)")
        
        return True
    except Exception as e:
        log(f"❌ Error validating structure: {e}")
        return False

def main():
    """Main validation process"""
    log("=" * 80)
    log("Geosite Validator")
    log("=" * 80)
    log("")
    
    geosite_file = OUTPUT_DIR / "geosite.dat"
    
    log(f"Validating: {geosite_file}")
    log("")
    
    # Check 1: File exists
    if not validate_file_exists(geosite_file):
        return 1
    
    log("")
    
    # Check 2: File readable
    if not validate_file_readable(geosite_file):
        return 1
    
    log("")
    
    # Check 3: Basic structure
    if not validate_basic_structure(geosite_file):
        return 1
    
    log("")
    
    # Calculate checksum
    log("Calculating SHA256 checksum...")
    checksum = calculate_sha256(geosite_file)
    log(f"SHA256: {checksum}")
    
    # Save checksum
    checksum_file = OUTPUT_DIR / "geosite.dat.sha256sum"
    with open(checksum_file, 'w', encoding='utf-8') as f:
        f.write(f"{checksum}  geosite.dat\n")
    log(f"Checksum saved to: {checksum_file}")
    
    log("")
    log("=" * 80)
    log("✅ BASIC VALIDATION PASSED")
    log("")
    log("IMPORTANT: This is basic file validation only.")
    log("For complete validation, test with Xray-core:")
    log("1. Place geosite.dat in Xray-core assets directory")
    log("2. Configure routing rules:")
    log("   - geosite:jp (Japanese services)")
    log("   - geosite:geo-jp (Geographic-restricted JP)")
    log("3. Test with known Japanese domains")
    log("4. Verify routing works as expected")
    log("=" * 80)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
