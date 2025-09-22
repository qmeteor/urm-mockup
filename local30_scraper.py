#!/usr/bin/env python3
"""
Local 30 Portal Scraper
Scrapes employer data from the Local 30 union portal
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import csv
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Local30Scraper:
    def __init__(self):
        self.base_url = "https://local30.goedge.ca"
        self.employment_url = "https://local30.goedge.ca/portal/L30V3DUE-SADM-N582-5555-DC7E9564173E/employment"
        self.session = requests.Session()
        
        # Set headers to mimic a real browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        self.employers = []
        
    def authenticate(self, username=None, password=None):
        """
        Handle authentication if needed.
        For now, assumes you're already logged in via browser session.
        """
        logger.info("Checking authentication status...")
        
        # Try to access the employment page
        try:
            response = self.session.get(self.employment_url, timeout=10)
            if response.status_code == 200:
                logger.info("Successfully accessed employment page")
                return True
            else:
                logger.warning(f"Could not access employment page. Status: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Error accessing employment page: {e}")
            return False
    
    def get_cookies_from_browser(self):
        """
        Instructions for getting cookies from your browser.
        This is needed since you're already logged in.
        """
        print("\n" + "="*60)
        print("COOKIE SETUP INSTRUCTIONS")
        print("="*60)
        print("Since you're already logged into the Local 30 portal:")
        print("1. Open your browser and go to the Local 30 portal")
        print("2. Press F12 to open Developer Tools")
        print("3. Go to the 'Application' or 'Storage' tab")
        print("4. Click on 'Cookies' in the left sidebar")
        print("5. Click on 'https://local30.goedge.ca'")
        print("6. Copy the cookie values (especially session cookies)")
        print("7. Run this script and paste the cookies when prompted")
        print("="*60 + "\n")
        
        return input("Enter cookies (or press Enter to continue without): ").strip()
    
    def set_cookies(self, cookie_string):
        """Set cookies from browser"""
        if cookie_string:
            try:
                # Parse cookie string and set cookies
                for cookie in cookie_string.split(';'):
                    if '=' in cookie:
                        name, value = cookie.strip().split('=', 1)
                        self.session.cookies.set(name, value)
                logger.info("Cookies set successfully")
            except Exception as e:
                logger.error(f"Error setting cookies: {e}")
    
    def scrape_employment_page(self):
        """Scrape the main employment page for employer listings"""
        logger.info("Scraping employment page...")
        
        try:
            response = self.session.get(self.employment_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for common patterns for employer listings
            employers_data = []
            
            # Try different selectors that might contain employer data
            selectors_to_try = [
                'table tr',  # Table rows
                '.employer',  # Elements with employer class
                '.company',   # Elements with company class
                '.business',  # Elements with business class
                '[data-employer]',  # Elements with data-employer attribute
                'div[class*="employer"]',  # Divs with employer in class name
                'div[class*="company"]',   # Divs with company in class name
                'li[class*="employer"]',   # List items with employer in class name
            ]
            
            for selector in selectors_to_try:
                elements = soup.select(selector)
                if elements and len(elements) > 1:  # More than just header
                    logger.info(f"Found {len(elements)} elements with selector: {selector}")
                    
                    for element in elements:
                        employer_data = self.extract_employer_data(element)
                        if employer_data:
                            employers_data.append(employer_data)
                    break
            
            # If no structured data found, look for any text that might be employer names
            if not employers_data:
                logger.info("No structured employer data found, looking for text patterns...")
                employers_data = self.extract_from_text(soup)
            
            self.employers.extend(employers_data)
            logger.info(f"Extracted {len(employers_data)} employers from employment page")
            
            return employers_data
            
        except Exception as e:
            logger.error(f"Error scraping employment page: {e}")
            return []
    
    def extract_employer_data(self, element):
        """Extract employer data from a single element"""
        try:
            employer = {}
            
            # Try to find employer name
            name_selectors = [
                'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
                '.name', '.company-name', '.employer-name',
                'strong', 'b', 'a'
            ]
            
            name = None
            for selector in name_selectors:
                name_elem = element.select_one(selector)
                if name_elem and name_elem.get_text(strip=True):
                    name = name_elem.get_text(strip=True)
                    break
            
            # If no name found, try getting text from the element itself
            if not name:
                text = element.get_text(strip=True)
                if text and len(text) > 2 and len(text) < 100:  # Reasonable length for company name
                    name = text
            
            if not name:
                return None
            
            # Extract other data
            text_content = element.get_text()
            
            # Look for phone numbers
            phone_match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text_content)
            phone = phone_match.group() if phone_match else None
            
            # Look for email addresses
            email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text_content)
            email = email_match.group() if email_match else None
            
            # Look for website URLs
            url_match = re.search(r'https?://[^\s<>"{}|\\^`\[\]]+', text_content)
            website = url_match.group() if url_match else None
            
            # Try to find address information
            address_patterns = [
                r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)',
                r'[A-Za-z\s]+,\s*[A-Z]{2}\s*\d{5}(?:-\d{4})?',  # City, State ZIP
            ]
            
            address = None
            for pattern in address_patterns:
                addr_match = re.search(pattern, text_content)
                if addr_match:
                    address = addr_match.group()
                    break
            
            employer = {
                'name': name,
                'phone': phone,
                'email': email,
                'website': website,
                'address': address,
                'source': 'local30_portal',
                'scraped_at': datetime.now().isoformat()
            }
            
            return employer
            
        except Exception as e:
            logger.error(f"Error extracting employer data: {e}")
            return None
    
    def extract_from_text(self, soup):
        """Extract employer names from unstructured text"""
        employers = []
        
        # Get all text and look for patterns that might be company names
        text = soup.get_text()
        
        # Common patterns for company names
        patterns = [
            r'([A-Z][a-zA-Z\s&]+(?:Inc|LLC|Ltd|Corp|Corporation|Company|Co\.?|Construction|Electric|Plumbing|Roofing))',
            r'([A-Z][a-zA-Z\s&]{10,50}(?:Inc|LLC|Ltd|Corp|Corporation|Company|Co\.?))',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                name = match.strip()
                if len(name) > 5 and len(name) < 100:  # Reasonable company name length
                    employers.append({
                        'name': name,
                        'source': 'local30_portal',
                        'scraped_at': datetime.now().isoformat()
                    })
        
        # Remove duplicates
        seen = set()
        unique_employers = []
        for emp in employers:
            if emp['name'] not in seen:
                seen.add(emp['name'])
                unique_employers.append(emp)
        
        return unique_employers
    
    def save_to_json(self, filename='local30_employers.json'):
        """Save employers data to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.employers, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {len(self.employers)} employers to {filename}")
        except Exception as e:
            logger.error(f"Error saving to JSON: {e}")
    
    def save_to_csv(self, filename='local30_employers.csv'):
        """Save employers data to CSV file"""
        if not self.employers:
            logger.warning("No employer data to save")
            return
        
        try:
            # Get all unique field names
            fieldnames = set()
            for employer in self.employers:
                fieldnames.update(employer.keys())
            fieldnames = sorted(list(fieldnames))
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(self.employers)
            
            logger.info(f"Saved {len(self.employers)} employers to {filename}")
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")
    
    def run(self):
        """Main scraping method"""
        logger.info("Starting Local 30 portal scraper...")
        
        # Check if we need cookies
        cookies = self.get_cookies_from_browser()
        if cookies:
            self.set_cookies(cookies)
        
        # Try to authenticate
        if not self.authenticate():
            logger.warning("Could not access the portal. Make sure you're logged in or provide cookies.")
            return
        
        # Scrape the employment page
        employers = self.scrape_employment_page()
        
        if employers:
            # Save the data
            self.save_to_json()
            self.save_to_csv()
            
            print(f"\n✅ Successfully scraped {len(employers)} employers!")
            print("Files created:")
            print("- local30_employers.json")
            print("- local30_employers.csv")
            print("\nNext step: Run 'python import_employers.py' to import into your URM portal")
        else:
            print("\n❌ No employer data found. The page structure might be different than expected.")
            print("You may need to:")
            print("1. Check if you're logged in correctly")
            print("2. Inspect the page HTML to find the correct selectors")
            print("3. Provide browser cookies for authentication")

def main():
    scraper = Local30Scraper()
    scraper.run()

if __name__ == "__main__":
    main()
