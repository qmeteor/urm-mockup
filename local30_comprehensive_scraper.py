#!/usr/bin/env python3
"""
Local 30 Comprehensive Employer Scraper
Scrapes ALL employers (806) from Local 30 portal and their detailed information
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import csv
import re
from datetime import datetime
import logging
from urllib.parse import urljoin, urlparse, parse_qs
import os

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Local30ComprehensiveScraper:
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
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'same-origin',
            'Cache-Control': 'max-age=0'
        })
        
        self.all_employers = []
        self.employer_details = {}
        
    def get_cookies_from_browser(self):
        """Instructions for getting cookies from browser"""
        print("\n" + "="*70)
        print("🔑 AUTHENTICATION REQUIRED")
        print("="*70)
        print("To scrape the Local 30 portal, we need your browser cookies.")
        print("\n📋 INSTRUCTIONS:")
        print("1. Open Chrome/Edge and go to: https://local30.goedge.ca/portal/...")
        print("2. Make sure you're logged in and can see the employers list")
        print("3. Press F12 to open Developer Tools")
        print("4. Go to 'Application' tab (Chrome) or 'Storage' tab (Edge)")
        print("5. Click 'Cookies' → 'https://local30.goedge.ca'")
        print("6. Copy ALL cookie values (select all, copy)")
        print("\n💡 The cookies should look like: name1=value1; name2=value2; ...")
        print("="*70 + "\n")
        
        return input("📝 Paste your cookies here (or press Enter to skip): ").strip()
    
    def set_cookies(self, cookie_string):
        """Set cookies from browser"""
        if cookie_string:
            try:
                # Parse cookie string and set cookies
                for cookie in cookie_string.split(';'):
                    if '=' in cookie.strip():
                        name, value = cookie.strip().split('=', 1)
                        self.session.cookies.set(name.strip(), value.strip())
                logger.info("✅ Cookies set successfully")
                return True
            except Exception as e:
                logger.error(f"❌ Error setting cookies: {e}")
                return False
        return False
    
    def test_authentication(self):
        """Test if we can access the portal"""
        logger.info("🔍 Testing authentication...")
        
        try:
            response = self.session.get(self.employment_url, timeout=15)
            
            if response.status_code == 200:
                # Check if we're actually logged in by looking for login indicators
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for signs that we're logged in (employers list, etc.)
                if "employer" in response.text.lower() or "company" in response.text.lower():
                    logger.info("✅ Successfully authenticated!")
                    return True
                else:
                    logger.warning("⚠️ Page loaded but might not be logged in")
                    return False
            else:
                logger.warning(f"⚠️ Could not access portal. Status: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Authentication test failed: {e}")
            return False
    
    def scrape_employers_list(self):
        """Scrape the main employers list to get all 806 employers"""
        logger.info("📋 Scraping employers list...")
        
        try:
            response = self.session.get(self.employment_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for the employers list container
            employers_data = []
            
            # Try multiple selectors to find employer listings
            selectors_to_try = [
                'table tbody tr',  # Table rows
                'div[class*="employer"]',  # Divs with employer in class
                'div[class*="company"]',   # Divs with company in class
                'li[class*="employer"]',   # List items
                'tr[class*="employer"]',   # Table rows
                '.employer-item',          # Specific employer item class
                '.company-item',           # Specific company item class
                '[data-employer-id]',      # Elements with employer ID
                'a[href*="employer"]',     # Links to employers
            ]
            
            found_employers = False
            for selector in selectors_to_try:
                elements = soup.select(selector)
                if elements and len(elements) > 5:  # More than just headers
                    logger.info(f"✅ Found {len(elements)} elements with selector: {selector}")
                    
                    for element in elements:
                        employer_data = self.extract_employer_from_list(element)
                        if employer_data:
                            employers_data.append(employer_data)
                    
                    found_employers = True
                    break
            
            # If no structured data found, try to extract from any clickable elements
            if not found_employers:
                logger.info("🔍 No structured employer list found, looking for clickable employer links...")
                employers_data = self.extract_employers_from_links(soup)
            
            # Look for pagination to get all employers
            pagination_data = self.find_pagination(soup)
            if pagination_data:
                logger.info(f"📄 Found pagination, will scrape {pagination_data['total_pages']} pages")
                for page_num in range(2, min(pagination_data['total_pages'] + 1, 50)):  # Limit to 50 pages max
                    page_employers = self.scrape_employers_page(page_num)
                    employers_data.extend(page_employers)
                    time.sleep(1)  # Be respectful
            
            self.all_employers = employers_data
            logger.info(f"📊 Total employers found: {len(employers_data)}")
            
            return employers_data
            
        except Exception as e:
            logger.error(f"❌ Error scraping employers list: {e}")
            return []
    
    def extract_employer_from_list(self, element):
        """Extract employer data from a list element"""
        try:
            employer = {}
            
            # Try to find employer name
            name_selectors = [
                'a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
                '.name', '.company-name', '.employer-name',
                'strong', 'b', 'td', 'div'
            ]
            
            name = None
            employer_link = None
            
            for selector in name_selectors:
                name_elem = element.select_one(selector)
                if name_elem:
                    # Check if it's a link (prefer links)
                    if name_elem.name == 'a':
                        employer_link = name_elem.get('href')
                        name = name_elem.get_text(strip=True)
                        break
                    elif name_elem.get_text(strip=True) and len(name_elem.get_text(strip=True)) > 2:
                        name = name_elem.get_text(strip=True)
            
            # If no name found, try getting text from the element itself
            if not name:
                text = element.get_text(strip=True)
                if text and 3 < len(text) < 100:  # Reasonable length for company name
                    name = text
                    # Check if element itself is a link
                    if element.name == 'a':
                        employer_link = element.get('href')
            
            if not name:
                return None
            
            # Clean up the name
            name = re.sub(r'\s+', ' ', name.strip())
            
            # Extract employer ID from link or data attributes
            employer_id = None
            if employer_link:
                # Extract ID from URL parameters or path
                if 'id=' in employer_link:
                    match = re.search(r'id=([^&]+)', employer_link)
                    if match:
                        employer_id = match.group(1)
                elif '/employer/' in employer_link:
                    match = re.search(r'/employer/([^/]+)', employer_link)
                    if match:
                        employer_id = match.group(1)
            
            # If no ID from link, try data attributes
            if not employer_id:
                employer_id = (element.get('data-employer-id') or 
                             element.get('data-id') or 
                             element.get('data-employer'))
            
            # Extract other basic info from the element
            text_content = element.get_text()
            
            # Look for phone numbers
            phone_match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text_content)
            phone = phone_match.group() if phone_match else None
            
            # Look for email addresses
            email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text_content)
            email = email_match.group() if email_match else None
            
            # Look for status indicators
            status = "Active"  # Default
            if "inactive" in text_content.lower() or "closed" in text_content.lower():
                status = "Inactive"
            
            employer = {
                'id': employer_id or f"emp_{hash(name) % 100000}",  # Generate ID if none found
                'name': name,
                'legalName': name,
                'phone': phone or 'NO PHONE NUMBER',
                'email': email or 'NO EMAIL',
                'status': status,
                'active': status == "Active",
                'source': 'local30_portal',
                'employer_link': employer_link,
                'scraped_at': datetime.now().isoformat()
            }
            
            return employer
            
        except Exception as e:
            logger.error(f"❌ Error extracting employer data: {e}")
            return None
    
    def extract_employers_from_links(self, soup):
        """Extract employers from clickable links"""
        employers = []
        
        # Find all links that might be employers
        links = soup.find_all('a', href=True)
        
        for link in links:
            href = link.get('href', '')
            text = link.get_text(strip=True)
            
            # Check if this looks like an employer link
            if (('/employer/' in href or 'employer' in href.lower() or 
                 'company' in href.lower() or 'business' in href.lower()) and 
                text and len(text) > 3 and len(text) < 100):
                
                # Extract employer ID
                employer_id = None
                if 'id=' in href:
                    match = re.search(r'id=([^&]+)', href)
                    if match:
                        employer_id = match.group(1)
                
                employers.append({
                    'id': employer_id or f"emp_{hash(text) % 100000}",
                    'name': text,
                    'legalName': text,
                    'phone': 'NO PHONE NUMBER',
                    'email': 'NO EMAIL',
                    'status': 'Active',
                    'active': True,
                    'source': 'local30_portal',
                    'employer_link': href,
                    'scraped_at': datetime.now().isoformat()
                })
        
        return employers
    
    def find_pagination(self, soup):
        """Find pagination information"""
        pagination_info = {'total_pages': 1, 'current_page': 1}
        
        # Look for pagination elements
        pagination_selectors = [
            '.pagination', '.pager', '.page-nav', '.page-numbers',
            '[class*="page"]', '[class*="pagination"]'
        ]
        
        for selector in pagination_selectors:
            pagination = soup.select_one(selector)
            if pagination:
                # Look for page numbers
                page_links = pagination.find_all('a', href=True)
                page_numbers = []
                
                for link in page_links:
                    text = link.get_text(strip=True)
                    if text.isdigit():
                        page_numbers.append(int(text))
                
                if page_numbers:
                    pagination_info['total_pages'] = max(page_numbers)
                    break
        
        return pagination_info
    
    def scrape_employers_page(self, page_num):
        """Scrape a specific page of employers"""
        try:
            # Try different pagination URL patterns
            page_urls = [
                f"{self.employment_url}?page={page_num}",
                f"{self.employment_url}&page={page_num}",
                f"{self.employment_url}?p={page_num}",
                f"{self.base_url}/employment?page={page_num}"
            ]
            
            for page_url in page_urls:
                try:
                    response = self.session.get(page_url)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        return self.extract_employers_from_links(soup)
                except:
                    continue
            
            return []
            
        except Exception as e:
            logger.error(f"❌ Error scraping page {page_num}: {e}")
            return []
    
    def scrape_employer_details(self, employer):
        """Scrape detailed information for a specific employer"""
        logger.info(f"🔍 Scraping details for: {employer['name']}")
        
        try:
            # Try to access the employer's detail page
            detail_urls = []
            
            if employer.get('employer_link'):
                detail_urls.append(employer['employer_link'])
                if not employer['employer_link'].startswith('http'):
                    detail_urls.append(urljoin(self.base_url, employer['employer_link']))
            
            # Try common detail page patterns
            employer_id = employer.get('id', '').replace('emp_', '')
            if employer_id:
                detail_urls.extend([
                    f"{self.base_url}/portal/L30V3DUE-SADM-N582-5555-DC7E9564173E/employer/{employer_id}",
                    f"{self.base_url}/employer/{employer_id}",
                    f"{self.employment_url}?employer={employer_id}"
                ])
            
            for detail_url in detail_urls:
                try:
                    response = self.session.get(detail_url, timeout=10)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        
                        # Extract detailed information
                        details = self.extract_employer_details_from_page(soup, employer)
                        if details:
                            return details
                            
                except Exception as e:
                    logger.debug(f"Could not access {detail_url}: {e}")
                    continue
            
            # If no detail page found, return basic info
            return employer
            
        except Exception as e:
            logger.error(f"❌ Error scraping details for {employer['name']}: {e}")
            return employer
    
    def extract_employer_details_from_page(self, soup, base_employer):
        """Extract detailed information from employer detail page"""
        details = base_employer.copy()
        
        try:
            # Look for contact information sections
            contact_selectors = [
                '.contact-info', '.contact', '.company-info', '.business-info',
                '[class*="contact"]', '[class*="info"]', 'address', '.address'
            ]
            
            for selector in contact_selectors:
                contact_section = soup.select_one(selector)
                if contact_section:
                    text = contact_section.get_text()
                    
                    # Extract phone
                    if details['phone'] == 'NO PHONE NUMBER':
                        phone_match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
                        if phone_match:
                            details['phone'] = phone_match.group()
                    
                    # Extract email
                    if details['email'] == 'NO EMAIL':
                        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
                        if email_match:
                            details['email'] = email_match.group()
                    
                    # Extract address
                    address_patterns = [
                        r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)[^,]*,\s*[A-Za-z\s]+,\s*[A-Z]{2}\s*\d{5}(?:-\d{4})?',
                        r'[A-Za-z\s]+,\s*[A-Z]{2}\s*\d{5}(?:-\d{4})?'
                    ]
                    
                    for pattern in address_patterns:
                        addr_match = re.search(pattern, text)
                        if addr_match:
                            details['address'] = addr_match.group()
                            break
            
            # Look for website
            website_link = soup.find('a', href=re.compile(r'^https?://'))
            if website_link and website_link.get('href'):
                details['website'] = website_link.get('href')
            
            # Look for contact person
            contact_person_selectors = [
                '[class*="contact-person"]', '[class*="manager"]', '[class*="owner"]',
                '.contact-name', '.person', 'strong'
            ]
            
            for selector in contact_person_selectors:
                person_elem = soup.select_one(selector)
                if person_elem:
                    person_text = person_elem.get_text(strip=True)
                    if person_text and len(person_text) < 50:  # Reasonable name length
                        details['contactPerson'] = person_text
                        break
            
            return details
            
        except Exception as e:
            logger.error(f"❌ Error extracting details: {e}")
            return details
    
    def save_employers_to_json(self, filename='local30_all_employers.json'):
        """Save all employers to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.all_employers, f, indent=2, ensure_ascii=False)
            logger.info(f"💾 Saved {len(self.all_employers)} employers to {filename}")
        except Exception as e:
            logger.error(f"❌ Error saving to JSON: {e}")
    
    def save_employers_to_csv(self, filename='local30_all_employers.csv'):
        """Save all employers to CSV file"""
        if not self.all_employers:
            logger.warning("⚠️ No employer data to save")
            return
        
        try:
            # Get all unique field names
            fieldnames = set()
            for employer in self.all_employers:
                fieldnames.update(employer.keys())
            fieldnames = sorted(list(fieldnames))
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(self.all_employers)
            
            logger.info(f"💾 Saved {len(self.all_employers)} employers to {filename}")
        except Exception as e:
            logger.error(f"❌ Error saving to CSV: {e}")
    
    def run_comprehensive_scrape(self):
        """Run the complete scraping process"""
        print("🚀 Local 30 Comprehensive Employer Scraper")
        print("=" * 60)
        
        # Get authentication
        cookies = self.get_cookies_from_browser()
        if cookies:
            self.set_cookies(cookies)
        
        # Test authentication
        if not self.test_authentication():
            print("\n❌ Authentication failed!")
            print("Please make sure you're logged into the Local 30 portal and provide valid cookies.")
            return False
        
        print("\n✅ Authentication successful!")
        print("📋 Starting comprehensive employer scraping...")
        
        # Step 1: Scrape employers list
        employers = self.scrape_employers_list()
        
        if not employers:
            print("\n❌ No employers found!")
            return False
        
        print(f"\n📊 Found {len(employers)} employers")
        
        # Step 2: Scrape detailed information for each employer
        print("\n🔍 Scraping detailed information for each employer...")
        detailed_employers = []
        
        for i, employer in enumerate(employers, 1):
            print(f"Progress: {i}/{len(employers)} - {employer['name']}")
            
            detailed_employer = self.scrape_employer_details(employer)
            detailed_employers.append(detailed_employer)
            
            # Be respectful - add delay
            time.sleep(0.5)
            
            # Save progress every 50 employers
            if i % 50 == 0:
                self.all_employers = detailed_employers
                self.save_employers_to_json(f'local30_employers_progress_{i}.json')
                print(f"💾 Progress saved at {i} employers")
        
        self.all_employers = detailed_employers
        
        # Step 3: Save final results
        print("\n💾 Saving final results...")
        self.save_employers_to_json()
        self.save_employers_to_csv()
        
        # Step 4: Summary
        print(f"\n✅ Scraping Complete!")
        print(f"📊 Total employers scraped: {len(self.all_employers)}")
        print(f"📁 Files created:")
        print(f"   - local30_all_employers.json")
        print(f"   - local30_all_employers.csv")
        
        return True

def main():
    scraper = Local30ComprehensiveScraper()
    scraper.run_comprehensive_scrape()

if __name__ == "__main__":
    main()
