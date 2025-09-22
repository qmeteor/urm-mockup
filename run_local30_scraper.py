#!/usr/bin/env python3
"""
Simple script to run the Local 30 portal scraper
"""

from local30_scraper import Local30Scraper

def main():
    print("🚀 Local 30 Portal Employer Scraper")
    print("=" * 50)
    
    scraper = Local30Scraper()
    scraper.run()

if __name__ == "__main__":
    main()
