#!/usr/bin/env python3
"""
Geosite Builder Script

Purpose: Build geosite.dat from curated domain lists
- Category 'jp': Japanese services from V2Fly and common JP domains
- Category 'geo-jp': Geographic-restricted JP services from CloudChaser

This script uses v2fly/domain-list-community tool to convert domain lists to .dat format.

Requirements:
- Go installed
- v2fly/domain-list-community cloned and built

Input sources:
- V2Fly domain-list-community (selected categories)
- Team CloudChaser domain-db/source/geo-jp

Output: output/geosite.dat
"""

import sys
import json
import shutil
import subprocess
from pathlib import Path
from datetime import datetime

# Paths
BASE_DIR = Path(__file__).parent.parent
CONFIG_FILE = BASE_DIR / "config" / "sources.json"
TEMP_DIR = BASE_DIR / "temp"
OUTPUT_DIR = BASE_DIR / "output"
LOG_FILE = BASE_DIR / "logs" / "build_geosite.log"

# External repos paths
V2FLY_DIR = TEMP_DIR / "domain-list-community"
CLOUDCHASER_DIR = TEMP_DIR / "domain-db"

# Custom data directory for our JP lists
CUSTOM_DATA_DIR = TEMP_DIR / "geosite-data"

def log(message):
    """Log message to console and file"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_msg = f"[{timestamp}] {message}"
    print(log_msg)
    
    LOG_FILE.parent.mkdir(exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_msg + "\n")

def check_go_installed():
    """Check if Go is installed"""
    try:
        result = subprocess.run(['go', 'version'], capture_output=True, text=True, check=True)
        log(f"Go installed: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        log("ERROR: Go is not installed or not in PATH")
        return False

def clone_or_update_repo(repo_url, target_dir, name):
    """Clone or update a git repository"""
    if target_dir.exists():
        log(f"{name} already exists, pulling latest...")
        try:
            result = subprocess.run(
                ['git', 'pull'],
                cwd=str(target_dir),
                capture_output=True,
                text=True,
                check=True
            )
            log(f"âœ… {name} updated")
            return True
        except subprocess.CalledProcessError as e:
            log(f"WARNING: Failed to pull {name}: {e.stderr}")
            return True  # Continue anyway with existing
    else:
        log(f"Cloning {name}...")
        try:
            result = subprocess.run(
                ['git', 'clone', '--depth', '1', repo_url, str(target_dir)],
                capture_output=True,
                text=True,
                check=True
            )
            log(f"âœ… {name} cloned")
            return True
        except subprocess.CalledProcessError as e:
            log(f"ERROR: Failed to clone {name}: {e.stderr}")
            return False

def prepare_custom_data_dir():
    """Prepare custom data directory with selected JP domains"""
    log("Preparing custom data directory...")
    
    # Clean and create custom data dir
    if CUSTOM_DATA_DIR.exists():
        shutil.rmtree(CUSTOM_DATA_DIR)
    CUSTOM_DATA_DIR.mkdir(parents=True)
    
    log(f"Custom data dir: {CUSTOM_DATA_DIR}")
    return True

def copy_file_with_dependencies(source_name, v2fly_data_dir, custom_data_dir, copied=None):
    """Recursively copy file and its dependencies"""
    if copied is None:
        copied = set()
    
    if source_name in copied:
        return
    
    source_file = v2fly_data_dir / source_name
    if not source_file.exists():
        log(f"  WARNING: Source not found: {source_name}")
        return
    
    # Read source file and find includes
    with open(source_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find all include: statements
    import re
    includes = re.findall(r'^include:([^\s@]+)', content, re.MULTILINE)
    
    # Copy dependencies first
    for inc in includes:
        copy_file_with_dependencies(inc, v2fly_data_dir, custom_data_dir, copied)
    
    # Copy this file
    dest_file = custom_data_dir / source_name
    shutil.copy2(source_file, dest_file)
    copied.add(source_name)
    log(f"  Copied: {source_name}" + (f" (with {len(includes)} dependencies)" if includes else ""))

def create_jp_category():
    """Create 'jp' category by aggregating V2Fly JP-related lists"""
    log("Creating 'jp' category...")
    
    # List of V2Fly categories/files to include in 'jp'
    # These are verified Japanese services
    jp_sources = [
        "category-bank-jp",
        "pixiv",
        "dmm",
        "rakuten",
        "line",
        "niconico",
        "mixi",
        "softbank",
        "category-ntp-jp",
    ]
    
    # Copy source files with dependencies to custom data dir
    log("Copying source files with dependencies to custom data directory...")
    copied = set()
    for source in jp_sources:
        copy_file_with_dependencies(source, V2FLY_DIR / "data", CUSTOM_DATA_DIR, copied)
    
    # Now create jp category that includes them
    jp_file = CUSTOM_DATA_DIR / "jp"
    
    with open(jp_file, 'w', encoding='utf-8') as f:
        f.write("# Japan Category - Curated Japanese services\n")
        f.write("# Aggregated from V2Fly domain-list-community\n")
        f.write(f"# Generated: {datetime.now().isoformat()}\n\n")
        
        for source in jp_sources:
            source_file = CUSTOM_DATA_DIR / source
            if source_file.exists():
                f.write(f"# Include: {source}\n")
                f.write(f"include:{source}\n\n")
    
    log(f"âœ… Created jp category: {jp_file}")
    log(f"   Total files copied: {len(copied)}")
    return True

def create_geojp_category():
    """Create 'geo-jp' category from CloudChaser source"""
    log("Creating 'geo-jp' category...")
    
    source_file = CLOUDCHASER_DIR / "source" / "geo-jp"
    
    if not source_file.exists():
        log(f"ERROR: CloudChaser geo-jp not found: {source_file}")
        return False
    
    # Copy and adapt CloudChaser geo-jp
    geojp_file = CUSTOM_DATA_DIR / "geo-jp"
    
    with open(source_file, 'r', encoding='utf-8') as src:
        content = src.read()
    
    # CloudChaser format is compatible with V2Fly
    # Just copy it
    with open(geojp_file, 'w', encoding='utf-8') as dst:
        dst.write("# Geographic-restricted Japanese services\n")
        dst.write("# Source: Team CloudChaser domain-db\n")
        dst.write(f"# Generated: {datetime.now().isoformat()}\n\n")
        dst.write(content)
    
    log(f"âœ… Created geo-jp category: {geojp_file}")
    return True

def build_geosite_dat():
    """Build geosite.dat using v2fly/domain-list-community tool"""
    log("Building geosite.dat...")
    
    # Check if v2fly tool is ready
    main_go = V2FLY_DIR / "main.go"
    if not main_go.exists():
        log(f"ERROR: V2Fly main.go not found: {main_go}")
        return False
    
    # Create a custom config to only output our categories
    # We'll use the custom data directory
    log(f"Using data directory: {CUSTOM_DATA_DIR}")
    log(f"Building in V2Fly directory: {V2FLY_DIR}")
    
    # Run go build command
    # The tool will read from datapath and generate dlc.dat
    try:
        result = subprocess.run(
            ['go', 'run', './', f'--datapath={str(CUSTOM_DATA_DIR)}', f'--outputdir={str(OUTPUT_DIR)}', '--outputname=geosite.dat'],
            cwd=str(V2FLY_DIR),
            capture_output=True,
            text=True,
            check=True,
            encoding='utf-8',
            errors='replace',
            timeout=300
        )
        log("âœ… Build completed successfully")
        log(result.stdout if result.stdout else "Build completed")
        
        if result.stderr:
            log(f"Build output: {result.stderr}")
        
        return True
    except subprocess.TimeoutExpired:
        log("ERROR: Build timed out (5 minutes)")
        return False
    except subprocess.CalledProcessError as e:
        log(f"ERROR: Build failed")
        log(f"Stdout: {e.stdout if e.stdout else 'None'}")
        log(f"Stderr: {e.stderr if e.stderr else 'None'}")
        return False
    except Exception as e:
        log(f"ERROR: Unexpected error: {str(e)}")
        return False

def verify_output():
    """Verify that output file was created"""
    output_file = OUTPUT_DIR / "geosite.dat"
    
    if output_file.exists():
        size_kb = output_file.stat().st_size / 1024
        log(f"âœ… Output file created: {output_file}")
        log(f"   Size: {size_kb:.2f} KB")
        return True
    else:
        log(f"âŒ Output file not found: {output_file}")
        return False

def main():
    """Main build process"""
    log("=" * 80)
    log("Geosite Builder - Tahap 3")
    log("=" * 80)
    log("")
    
    # Check prerequisites
    log("Checking prerequisites...")
    
    if not check_go_installed():
        log("")
        log("=" * 80)
        log("âš ï¸  PREREQUISITES MISSING")
        log("Please install Go from: https://go.dev/dl/")
        log("=" * 80)
        return 1
    
    log("")
    
    # Clone/update source repositories
    log("Fetching source repositories...")
    
    if not clone_or_update_repo(
        "https://github.com/v2fly/domain-list-community.git",
        V2FLY_DIR,
        "V2Fly domain-list-community"
    ):
        return 1
    
    if not clone_or_update_repo(
        "https://github.com/Team-CloudChaser/domain-db.git",
        CLOUDCHASER_DIR,
        "CloudChaser domain-db"
    ):
        return 1
    
    log("")
    
    # Prepare custom data directory
    if not prepare_custom_data_dir():
        return 1
    
    log("")
    
    # Create categories
    log("Creating domain categories...")
    
    if not create_jp_category():
        return 1
    
    if not create_geojp_category():
        return 1
    
    log("")
    
    # Build .dat file
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    if not build_geosite_dat():
        log("")
        log("=" * 80)
        log("âŒ BUILD FAILED")
        log("=" * 80)
        return 1
    
    log("")
    
    # Verify output
    if not verify_output():
        log("")
        log("=" * 80)
        log("âŒ OUTPUT VERIFICATION FAILED")
        log("=" * 80)
        return 1
    
    log("")
    log("=" * 80)
    log("âœ… BUILD SUCCESS")
    log(f"Output: {OUTPUT_DIR / 'geosite.dat'}")
    log("")
    log("Categories included:")
    log("  - jp: Japanese services (banks, media, tech)")
    log("  - geo-jp: Geographic-restricted JP services")
    log("")
    log("Next steps:")
    log("1. Validate geosite.dat")
    log("2. Test with Xray-core/V2RayNG")
    log("=" * 80)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

