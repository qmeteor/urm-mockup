#!/usr/bin/env python3
"""
Main script to scrape Local 30 portal and import into URM Portal
"""

import os
import sys
from local30_comprehensive_scraper import Local30ComprehensiveScraper
from import_to_urm_portal import URMDataImporter

def main():
    print("🚀 Local 30 to URM Portal Data Migration")
    print("=" * 50)
    print("This script will:")
    print("1. Scrape all employers from Local 30 portal")
    print("2. Import the data into your URM portal")
    print("=" * 50)
    
    # Step 1: Scrape data
    print("\n📋 STEP 1: Scraping Local 30 Portal")
    print("-" * 40)
    
    scraper = Local30ComprehensiveScraper()
    success = scraper.run_comprehensive_scrape()
    
    if not success:
        print("\n❌ Scraping failed. Please check your authentication and try again.")
        return
    
    # Step 2: Import data
    print("\n📥 STEP 2: Importing to URM Portal")
    print("-" * 40)
    
    importer = URMDataImporter()
    import_success = importer.run_import()
    
    if not import_success:
        print("\n❌ Import failed. Please check the scraped data files.")
        return
    
    print("\n🎉 MIGRATION COMPLETE!")
    print("=" * 50)
    print("✅ All employers have been scraped and imported")
    print("🌐 You can now view the updated employers list in your browser:")
    print("   union-portal-phase2-employers-detail-plus/employers-list.html")
    print("\n📁 Generated files:")
    print("   - local30_all_employers.json (raw scraped data)")
    print("   - local30_all_employers.csv (raw scraped data)")
    print("   - react-admin-mock/src/data/employers.js (URM format)")
    print("   - Updated employers-list.html")
    print("   - Individual employer pages")

if __name__ == "__main__":
    main()
