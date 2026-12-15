#!/usr/bin/env python3
"""GeoIP Builder Script

Purpose: Build geoip.dat from MMDB source using v2ray/geoip tool
- Extract Japan (JP) IPv4 addresses only
- Output Xray-core compatible .dat format
- Category: jp

This script uses v2ray/geoip CLI tool (golang-based) to convert MMDB to .dat format.

Requirements:
- Go installed
- v2ray/geoip tool: go install -v github.com/v2fly/geoip@latest

Input: ip66.mmdb (or configured source)
Output: output/geoip.dat
"""

import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime

# Paths
BASE_DIR = Path(__file__).parent.parent
CONFIG_FILE = BASE_DIR / "config" / "sources.json"
DATABASE_DIR = Path(r"D:\Geoip&Geosites Database\database")
OUTPUT_DIR = BASE_DIR / "output"
LOG_FILE = BASE_DIR / "logs" / "build_geoip.log"
TEMP_DIR = BASE_DIR / "temp"

def log(message):
    """Log message to console and file"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_msg = f"[{timestamp}] {message}"
    print(log_msg)
    
    LOG_FILE.parent.mkdir(exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_msg + "\n")

def load_config():
    """Load source configuration"""
    with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def check_go_installed():
    """Check if Go is installed"""
    try:
        result = subprocess.run(['go', 'version'], capture_output=True, text=True, check=True)
        log(f"Go installed: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        log("ERROR: Go is not installed or not in PATH")
        log("Install from: https://go.dev/dl/")
        return False

def check_geoip_tool_installed():
    """Check if v2ray/geoip tool is installed"""
    try:
        result = subprocess.run(['geoip', '-h'], capture_output=True, text=True)
        log("v2ray/geoip tool is installed")
        return True
    except FileNotFoundError:
        log("v2ray/geoip tool not found")
        return False

def install_geoip_tool():
    """Install v2ray/geoip tool"""
    log("Installing v2ray/geoip tool...")
    try:
        result = subprocess.run(
            ['go', 'install', '-v', 'github.com/v2fly/geoip@latest'],
            capture_output=True,
            text=True,
            check=True
        )
        log("✅ v2ray/geoip tool installed successfully")
        log(result.stdout if result.stdout else "Installation completed")
        return True
    except subprocess.CalledProcessError as e:
        log(f"ERROR: Failed to install v2ray/geoip tool")
        log(f"Stdout: {e.stdout}")
        log(f"Stderr: {e.stderr}")
        return False

def create_geoip_config(mmdb_path, output_name="jp"):
    """Create config.json for v2ray/geoip tool"""
    TEMP_DIR.mkdir(exist_ok=True)
    
    # v2ray/geoip tool expects "uri" field for maxmindMMDB type
    # and seems to look for specific field names
    config = {
        "input": [
            {
                "type": "maxmindMMDB",
                "action": "add",
                "args": {
                    "uri": str(mmdb_path),  # Use 'uri' instead of 'country'
                    "wantedList": ["jp"],   # Only extract JP
                    "onlyIPType": "ipv4"    # IPv4 only
                }
            }
        ],
        "output": [
            {
                "type": "v2rayGeoIPDat",
                "action": "output",
                "args": {
                    "outputName": f"{output_name}.dat",
                    "outputDir": str(OUTPUT_DIR),
                    "wantedList": ["jp"]  # Ensure we only get JP
                }
            }
        ]
    }
    
    config_path = TEMP_DIR / "geoip_config.json"
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2)
    
    log(f"Created geoip config: {config_path}")
    return config_path

def build_with_geoip_tool(config_path):
    """Run v2ray/geoip tool to build .dat file"""
    log("Running v2ray/geoip tool...")
    
    try:
        result = subprocess.run(
            ['geoip', '-c', str(config_path)],
            capture_output=True,
            text=True,
            check=True,
            cwd=str(BASE_DIR),
            encoding='utf-8',
            errors='replace'  # Replace problematic chars instead of failing
        )
        log("✅ geoip tool completed successfully")
        log(result.stdout if result.stdout else "Build completed")
        
        if result.stderr:
            log(f"Stderr: {result.stderr}")
        
        return True
    except subprocess.CalledProcessError as e:
        log(f"ERROR: geoip tool failed")
        log(f"Stdout: {e.stdout if e.stdout else 'None'}")
        log(f"Stderr: {e.stderr if e.stderr else 'None'}")
        return False
    except Exception as e:
        log(f"ERROR: Unexpected error: {str(e)}")
        return False

def verify_output(output_path):
    """Verify that output file was created"""
    if output_path.exists():
        size_mb = output_path.stat().st_size / (1024 * 1024)
        log(f"✅ Output file created: {output_path}")
        log(f"   Size: {size_mb:.2f} MB")
        return True
    else:
        log(f"❌ Output file not found: {output_path}")
        return False

def main():
    """Main build process"""
    log("=" * 80)
    log("GeoIP Builder - Tahap 2")
    log("=" * 80)
    log("")
    
    # Check prerequisites
    log("Checking prerequisites...")
    
    if not check_go_installed():
        log("")
        log("=" * 80)
        log("⚠️  PREREQUISITES MISSING")
        log("Please install Go from: https://go.dev/dl/")
        log("=" * 80)
        return 1
    
    if not check_geoip_tool_installed():
        log("v2ray/geoip tool not installed, attempting to install...")
        if not install_geoip_tool():
            log("")
            log("=" * 80)
            log("⚠️  TOOL INSTALLATION FAILED")
            log("Manual installation:")
            log("  go install -v github.com/v2fly/geoip@latest")
            log("=" * 80)
            return 1
    
    log("")
    
    # Load config
    log("Loading configuration...")
    config = load_config()
    
    geoip_source = config['geoip']['primary_source']
    mmdb_file = geoip_source['file']
    mmdb_path = DATABASE_DIR / mmdb_file
    
    log(f"Source: {mmdb_file}")
    log(f"Path: {mmdb_path}")
    
    if not mmdb_path.exists():
        log(f"ERROR: MMDB file not found: {mmdb_path}")
        return 1
    
    log("")
    
    # Create geoip config
    log("Creating v2ray/geoip configuration...")
    config_path = create_geoip_config(mmdb_path)
    log("")
    
    # Build .dat
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    log("Building geoip.dat...")
    if not build_with_geoip_tool(config_path):
        log("")
        log("=" * 80)
        log("❌ BUILD FAILED")
        log("=" * 80)
        return 1
    
    log("")
    
    # Verify output
    output_path = OUTPUT_DIR / "jp.dat"
    if not verify_output(output_path):
        log("")
        log("=" * 80)
        log("❌ OUTPUT VERIFICATION FAILED")
        log("=" * 80)
        return 1
    
    log("")
    log("=" * 80)
    log("✅ BUILD SUCCESS")
    log(f"Output: {output_path}")
    log("")
    log("Next steps:")
    log("1. Test file with Xray-core")
    log("2. Verify routing rules work correctly")
    log("=" * 80)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
