#!/usr/bin/env python3
"""
Run the Local 30 scraper with pre-configured cookies
"""

from local30_comprehensive_scraper import Local30ComprehensiveScraper

def main():
    print("🚀 Local 30 Portal Scraper with Cookies")
    print("=" * 50)
    
    # Pre-configured cookies from the user
    cookies = "ezclientid=7bc7481b-1e1f-4167-abf9-a18aafa9a43d; eztoken=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJuYW1lIjoiRHVlcyBBZG1pbiIsInJwaWQiOiJMMzBWM0RVRS1TQURNLU41ODItNTU1NS1EQzdFOTU2NDE3M0UiLCJscGlkIjoiRkIwMjA1MUItQ0U5Ri00M0JELThGREQtODU2MDg2MkE0Qzg0IiwidWlkIjoiWWRiUHIwbEt0NlF5SjFKRURNanNJU2JPcHR6MSIsImVtYWlsIjoiZHVlc0BzbXdpYS1sMzAuY29tIiwibmJmIjoxNzU4NDcyNzA0LCJleHAiOjE3NTkwNzc1MDQsImlhdCI6MTc1ODQ3MjcwNH0.ODGGpzivQp99LBopMEgz1RG0z9_P4KNtKVq6kQGkPLY; tawkconnectiontime=0; twk_uuid_5f34083d4c7806354da5d89b=%7B%22uuid%22%3A%221.PUuTyverlzDxOMwKbaJ4kCwuwWhiLXCzMkkOQZ98fMAq8nufkSYatGd055KGECYhftoAmUcXKgf56QhZa3KMxLv3yYHMPzdC4nnCYdkHQwjWTUVjM%22%2C%22version%22%3A3%2C%22domain%22%3A%22goedge.ca%22%2C%22ts%22%3A1758472712195%7D"
    
    scraper = Local30ComprehensiveScraper()
    
    # Set cookies directly
    print("🔑 Setting authentication cookies...")
    scraper.set_cookies(cookies)
    
    # Test authentication
    print("🔍 Testing authentication...")
    if not scraper.test_authentication():
        print("❌ Authentication failed!")
        return
    
    print("✅ Authentication successful!")
    print("📋 Starting employer scraping...")
    
    # Run the scraping
    success = scraper.run_comprehensive_scrape()
    
    if success:
        print("\n🎉 Scraping Complete!")
        print("📁 Check the generated files:")
        print("   - local30_all_employers.json")
        print("   - local30_all_employers.csv")
        
        # Now import to URM portal
        print("\n📥 Importing to URM Portal...")
        from import_to_urm_portal import URMDataImporter
        importer = URMDataImporter()
        importer.run_import()
        
        print("\n✅ ALL DONE! Your URM portal now has the Local 30 employer data!")
    else:
        print("❌ Scraping failed!")

if __name__ == "__main__":
    main()
