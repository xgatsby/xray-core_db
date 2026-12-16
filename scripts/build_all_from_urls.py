#!/usr/bin/env python3
"""
Complete rebuild pipeline from URL sources only
Downloads, inspects, and builds both GeoIP and Geosite from upstream GitHub/URL sources
No local MMDB files used
"""

import requests
import hashlib
import json
import subprocess
import shutil
from pathlib import Path
from datetime import datetime

class BuildPipeline:
    def __init__(self, project_root):
        self.project_root = Path(project_root)
        self.temp_dir = self.project_root / "temp"
        self.output_dir = self.project_root / "output"
        self.logs_dir = self.project_root / "logs"
        
        # Create directories
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        self.build_log = []
    
    def log(self, message, level="INFO"):
        """Log message"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        print(log_entry)
        self.build_log.append(log_entry)
    
    def download_file(self, url, output_path, description=""):
        """Download file from URL"""
        self.log(f"Downloading {description}: {url}")
        try:
            response = requests.get(url, stream=True, timeout=60)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            file_size = output_path.stat().st_size
            self.log(f"[OK] Downloaded: {file_size:,} bytes ({file_size / 1024:.2f} KB)")
            return True, file_size
        except Exception as e:
            self.log(f"[FAIL] Download failed: {e}", "ERROR")
            return False, 0
    
    def calculate_sha256(self, file_path):
        """Calculate SHA256"""
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        return sha256.hexdigest().upper()
    
    def clone_repo(self, repo_url, target_dir, branch="master"):
        """Clone GitHub repository"""
        self.log(f"Cloning repository: {repo_url}")
        try:
            if target_dir.exists():
                self.log(f"Repository already exists: {target_dir}")
                # Pull latest
                subprocess.run(
                    ["git", "-C", str(target_dir), "pull"],
                    check=True,
                    capture_output=True
                )
                self.log(f"âœ“ Updated repository")
            else:
                subprocess.run(
                    ["git", "clone", "--depth", "1", "-b", branch, repo_url, str(target_dir)],
                    check=True,
                    capture_output=True
                )
                self.log(f"âœ“ Cloned repository")
            return True
        except subprocess.CalledProcessError as e:
            self.log(f"âœ— Git operation failed: {e}", "ERROR")
            return False
    
    def build_geoip_sources(self):
        """Download and inspect all GeoIP sources"""
        self.log("=" * 70)
        self.log("PHASE 1: DOWNLOAD GEOIP SOURCES")
        self.log("=" * 70)
        
        sources = {
            "metacubex": {
                "url": "https://cdn.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@release/geoip-lite.dat",
                "file": self.temp_dir / "metacubex-geoip-lite.dat",
                "priority": 1
            },
            "loyalsoldier": {
                "url": "https://raw.githubusercontent.com/Loyalsoldier/geoip/release/dat/jp.dat",
                "file": self.temp_dir / "loyalsoldier-jp.dat",
                "priority": 2
            },
            "v2fly": {
                "url": "https://github.com/v2fly/geoip/releases/latest/download/geoip.dat",
                "file": self.temp_dir / "v2fly-geoip.dat",
                "priority": 3
            }
        }
        
        results = {}
        
        for name, info in sources.items():
            self.log(f"\n--- Downloading {name} ---")
            success, size = self.download_file(info["url"], info["file"], name)
            
            if success:
                sha256 = self.calculate_sha256(info["file"])
                results[name] = {
                    "success": True,
                    "file": str(info["file"]),
                    "size": size,
                    "sha256": sha256,
                    "priority": info["priority"],
                    "url": info["url"]
                }
                self.log(f"SHA256: {sha256}")
            else:
                results[name] = {
                    "success": False,
                    "priority": info["priority"]
                }
        
        return results
    
    def build_geosite_sources(self):
        """Clone and prepare Geosite sources"""
        self.log("=" * 70)
        self.log("PHASE 2: CLONE GEOSITE SOURCES")
        self.log("=" * 70)
        
        sources = {
            "v2fly-domain-list": {
                "url": "https://github.com/v2fly/domain-list-community.git",
                "dir": self.temp_dir / "domain-list-community",
                "branch": "master",
                "category_for": "jp"
            },
            "cloudchaser-domain-db": {
                "url": "https://github.com/Team-CloudChaser/domain-db.git",
                "dir": self.temp_dir / "domain-db",
                "branch": "main",
                "category_for": "geo-jp"
            }
        }
        
        results = {}
        
        for name, info in sources.items():
            self.log(f"\n--- Cloning {name} ---")
            success = self.clone_repo(info["url"], info["dir"], info["branch"])
            
            if success:
                results[name] = {
                    "success": True,
                    "dir": str(info["dir"]),
                    "url": info["url"],
                    "category_for": info["category_for"]
                }
            else:
                results[name] = {
                    "success": False
                }
        
        return results
    
    def select_primary_geoip(self, geoip_results):
        """Select primary GeoIP source based on priority and success"""
        self.log("=" * 70)
        self.log("PHASE 3: SELECT PRIMARY GEOIP SOURCE")
        self.log("=" * 70)
        
        # Sort by priority
        sorted_sources = sorted(
            [(name, data) for name, data in geoip_results.items() if data.get("success")],
            key=lambda x: x[1]["priority"]
        )
        
        if not sorted_sources:
            self.log("âœ— No GeoIP sources available", "ERROR")
            return None
        
        primary_name, primary_data = sorted_sources[0]
        self.log(f"âœ“ Selected primary source: {primary_name}")
        self.log(f"  Priority: {primary_data['priority']}")
        self.log(f"  File: {primary_data['file']}")
        self.log(f"  Size: {primary_data['size'] / 1024:.2f} KB")
        
        return primary_name, primary_data
    
    def build_final_outputs(self, geoip_source, geosite_sources):
        """Build final geoip.dat and geosite.dat"""
        self.log("=" * 70)
        self.log("PHASE 4: BUILD FINAL OUTPUTS")
        self.log("=" * 70)
        
        # Build GeoIP
        self.log("\n--- Building geoip.dat ---")
        if geoip_source:
            source_name, source_data = geoip_source
            
            if source_name == "metacubex":
                # Extract JP from metacubex using existing script logic
                self.log("Extracting JP category from MetaCubeX...")
                try:
                    # Import and use the extraction function directly
                    import sys
                    sys.path.insert(0, str(self.project_root / "scripts"))
                    from build_geoip_from_metacubex import extract_jp_category, write_geoip_dat
                    
                    source_file = Path(source_data["file"])
                    jp_data = extract_jp_category(source_file)
                    
                    if jp_data:
                        # Write to geoip.dat
                        target_file = self.output_dir / "geoip.dat"
                        write_geoip_dat(target_file, jp_data)
                        
                        # Calculate checksums
                        file_size = target_file.stat().st_size
                        sha256 = self.calculate_sha256(target_file)
                        
                        self.log(f"âœ“ geoip.dat created: {file_size / 1024:.2f} KB")
                        self.log(f"  CIDRs: {jp_data['cidr_count']}")
                        self.log(f"  SHA256: {sha256}")
                        
                        # Save SHA256
                        with open(self.output_dir / "geoip.dat.sha256sum", 'w') as f:
                            f.write(f"{sha256}  geoip.dat\n")
                    else:
                        self.log("âœ— JP category not found in MetaCubeX", "ERROR")
                except Exception as e:
                    self.log(f"âœ— Failed to build from {source_name}: {e}", "ERROR")
            
            elif source_name == "loyalsoldier":
                # Loyalsoldier jp.dat already Japan-only
                source_file = Path(source_data["file"])
                target_file = self.output_dir / "geoip.dat"
                shutil.copy(source_file, target_file)
                
                file_size = target_file.stat().st_size
                sha256 = self.calculate_sha256(target_file)
                
                self.log(f"âœ“ geoip.dat created from {source_name}: {file_size / 1024:.2f} KB")
                self.log(f"  SHA256: {sha256}")
                
                # Save SHA256
                with open(self.output_dir / "geoip.dat.sha256sum", 'w') as f:
                    f.write(f"{sha256}  geoip.dat\n")
            
            else:
                self.log(f"âš  Source {source_name} requires extraction logic", "WARNING")
        
        # Build Geosite
        self.log("\n--- Building geosite.dat ---")
        if all(geosite_sources.get(s, {}).get("success") for s in ["v2fly-domain-list", "cloudchaser-domain-db"]):
            self.log("Building geosite from V2Fly + CloudChaser...")
            try:
                # Import and use the build function directly
                import sys
                sys.path.insert(0, str(self.project_root / "scripts"))
                
                # Run the existing build_geosite logic
                # For now, just call subprocess with working directory
                result = subprocess.run(
                    ["python", "build_geosite.py"],
                    cwd=str(self.project_root / "scripts"),
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0:
                    geosite_file = self.output_dir / "geosite.dat"
                    if geosite_file.exists():
                        file_size = geosite_file.stat().st_size
                        sha256 = self.calculate_sha256(geosite_file)
                        
                        self.log(f"âœ“ geosite.dat created: {file_size / 1024:.2f} KB")
                        self.log(f"  SHA256: {sha256}")
                        
                        # Save SHA256
                        with open(self.output_dir / "geosite.dat.sha256sum", 'w') as f:
                            f.write(f"{sha256}  geosite.dat\n")
                    else:
                        self.log("âœ— geosite.dat not found after build", "ERROR")
                        self.log(f"stdout: {result.stdout}", "DEBUG")
                        self.log(f"stderr: {result.stderr}", "DEBUG")
                else:
                    self.log(f"âœ— Failed to build geosite.dat: return code {result.returncode}", "ERROR")
                    self.log(f"stdout: {result.stdout}", "DEBUG")
                    self.log(f"stderr: {result.stderr}", "DEBUG")
            except Exception as e:
                self.log(f"âœ— Failed to build geosite.dat: {e}", "ERROR")
        else:
            self.log("âœ— Geosite sources incomplete", "ERROR")
    
    def save_build_manifest(self, geoip_results, geosite_results, primary_geoip):
        """Save build manifest"""
        manifest = {
            "build_time": datetime.now().isoformat(),
            "build_type": "url_sources_only",
            "geoip": {
                "sources_downloaded": geoip_results,
                "primary_source": primary_geoip[0] if primary_geoip else None,
                "output": "geoip.dat"
            },
            "geosite": {
                "sources_cloned": geosite_results,
                "output": "geosite.dat"
            },
            "log": self.build_log
        }
        
        manifest_file = self.logs_dir / f"build-manifest-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
        with open(manifest_file, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        
        self.log(f"âœ“ Build manifest saved: {manifest_file}")
    
    def run(self):
        """Run complete build pipeline"""
        self.log("=" * 70)
        self.log("COMPLETE BUILD PIPELINE FROM URL SOURCES")
        self.log("=" * 70)
        self.log(f"Project root: {self.project_root}")
        self.log(f"Build started: {datetime.now().isoformat()}")
        self.log("")
        
        # Phase 1: Download GeoIP sources
        geoip_results = self.build_geoip_sources()
        
        # Phase 2: Clone Geosite sources
        geosite_results = self.build_geosite_sources()
        
        # Phase 3: Select primary GeoIP
        primary_geoip = self.select_primary_geoip(geoip_results)
        
        # Phase 4: Build final outputs
        self.build_final_outputs(primary_geoip, geosite_results)
        
        # Save manifest
        self.save_build_manifest(geoip_results, geosite_results, primary_geoip)
        
        self.log("")
        self.log("=" * 70)
        self.log("BUILD COMPLETE")
        self.log("=" * 70)

def main():
    project_root = Path("D:/Geoip&Geosites Database/xray-core_db")
    pipeline = BuildPipeline(project_root)
    pipeline.run()

if __name__ == "__main__":
    main()

