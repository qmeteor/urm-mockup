#!/usr/bin/env python3
"""
Yellow Pages Canada Scraper
Specialized scraper for Yellow Pages Canada business directory
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import re
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class YellowPagesScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        
    def clean_text(self, text: str) -> str:
        """Clean and normalize text data"""
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text.strip())
    
    def extract_phone(self, text: str) -> str:
        """Extract phone number from text"""
        phone_patterns = [
            r'(\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4})',
            r'(\([0-9]{3}\)\s?[0-9]{3}[-.\s]?[0-9]{4})',
            r'([0-9]{3}[-.\s]?[0-9]{3}[-.\s]?[0-9]{4})'
        ]
        
        for pattern in phone_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return ""
    
    def scrape_yellow_pages_search(self, category: str, location: str, max_pages: int = 3) -> List[Dict]:
        """Scrape Yellow Pages Canada for specific category and location"""
        logger.info(f"Scraping Yellow Pages for {category} in {location}")
        
        all_businesses = []
        
        for page in range(1, max_pages + 1):
            url = f"https://www.yellowpages.ca/search/si/{page}/{category.replace(' ', '+')}/{location.replace(' ', '+')}"
            logger.info(f"Scraping page {page}: {url}")
            
            try:
                response = self.session.get(url, timeout=15)
                response.raise_for_status()
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Yellow Pages specific selectors
                business_listings = soup.find_all('div', class_='listing')
                
                if not business_listings:
                    # Try alternative selectors
                    business_listings = soup.find_all('div', class_='resultItem')
                
                page_businesses = []
                for listing in business_listings:
                    business_data = self.extract_yellow_pages_business(listing)
                    if business_data:
                        page_businesses.append(business_data)
                
                all_businesses.extend(page_businesses)
                logger.info(f"Found {len(page_businesses)} businesses on page {page}")
                
                # Check if there are more pages
                if not page_businesses:
                    logger.info("No more businesses found, stopping pagination")
                    break
                
                # Be respectful - add delay between requests
                time.sleep(3)
                
            except Exception as e:
                logger.error(f"Error scraping page {page}: {e}")
                break
        
        logger.info(f"Total businesses found: {len(all_businesses)}")
        return all_businesses
    
    def extract_yellow_pages_business(self, listing) -> Optional[Dict]:
        """Extract business data from Yellow Pages listing"""
        try:
            # Business name
            name_element = listing.find('a', class_='listing__name--link')
            if not name_element:
                name_element = listing.find('h3')
            
            business_name = self.clean_text(name_element.get_text()) if name_element else ""
            
            if not business_name:
                return None
            
            # Address
            address_element = listing.find('span', class_='listing__address')
            if not address_element:
                address_element = listing.find('div', class_='address')
            
            address = self.clean_text(address_element.get_text()) if address_element else ""
            
            # Phone number
            phone_element = listing.find('a', href=re.compile(r'tel:'))
            if not phone_element:
                phone_element = listing.find('span', class_='listing__phone')
            
            phone = ""
            if phone_element:
                phone_text = phone_element.get_text() if hasattr(phone_element, 'get_text') else str(phone_element)
                phone = self.extract_phone(phone_text)
            
            # Website
            website_element = listing.find('a', class_='listing__website')
            website = ""
            if website_element and website_element.get('href'):
                website = website_element.get('href')
            
            # Category/Industry
            category_element = listing.find('span', class_='listing__category')
            category = self.clean_text(category_element.get_text()) if category_element else ""
            
            # Rating (if available)
            rating_element = listing.find('span', class_='rating')
            rating = self.clean_text(rating_element.get_text()) if rating_element else ""
            
            # Description
            description_element = listing.find('p', class_='listing__description')
            description = self.clean_text(description_element.get_text()) if description_element else ""
            
            # Convert to union portal format
            employer_data = {
                'name': business_name,
                'legalName': business_name,
                'address': address,
                'workPhone': phone if phone else 'NO PHONE NUMBER',
                'faxPhone': '',
                'website': website if website else 'no website...',
                'contactPerson': '',
                'contactPhone': 'NO PHONE NUMBER',
                'contactEmail': 'NO EMAIL',
                'active': True,
                'category': category,
                'rating': rating,
                'description': description,
                'source': 'yellow_pages_ca'
            }
            
            return employer_data
            
        except Exception as e:
            logger.error(f"Error extracting business data: {e}")
            return None
    
    def scrape_multiple_searches(self, searches: List[Dict]) -> List[Dict]:
        """Scrape multiple Yellow Pages searches"""
        all_results = []
        
        for search in searches:
            category = search.get('category', '')
            location = search.get('location', '')
            max_pages = search.get('max_pages', 3)
            
            logger.info(f"Starting search: {category} in {location}")
            results = self.scrape_yellow_pages_search(category, location, max_pages)
            all_results.extend(results)
            
            # Longer delay between different searches
            time.sleep(5)
        
        # Remove duplicates based on business name and address
        unique_results = []
        seen = set()
        
        for result in all_results:
            key = (result['name'], result['address'])
            if key not in seen:
                unique_results.append(result)
                seen.add(key)
        
        logger.info(f"Total unique businesses found: {len(unique_results)}")
        return unique_results

def main():
    """Main function to run Yellow Pages scraper"""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    scraper = YellowPagesScraper()
    
    # Define searches to perform
    searches = [
        {'category': 'construction companies', 'location': 'Toronto ON', 'max_pages': 3},
        {'category': 'electrical contractors', 'location': 'Toronto ON', 'max_pages': 3},
        {'category': 'plumbing companies', 'location': 'Toronto ON', 'max_pages': 3},
        {'category': 'roofing companies', 'location': 'Toronto ON', 'max_pages': 3},
        {'category': 'sheet metal contractors', 'location': 'Toronto ON', 'max_pages': 3},
        {'category': 'HVAC contractors', 'location': 'Toronto ON', 'max_pages': 3},
        {'category': 'construction companies', 'location': 'Mississauga ON', 'max_pages': 2},
        {'category': 'electrical contractors', 'location': 'Mississauga ON', 'max_pages': 2},
        {'category': 'construction companies', 'location': 'Hamilton ON', 'max_pages': 2},
        {'category': 'electrical contractors', 'location': 'Hamilton ON', 'max_pages': 2},
    ]
    
    # Run scraping
    results = scraper.scrape_multiple_searches(searches)
    
    # Save results
    with open('yellow_pages_employers.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    # Print summary
    print(f"\nYellow Pages Scraping Summary:")
    print(f"Total employers found: {len(results)}")
    
    # Show sample data
    if results:
        print(f"\nSample employer data:")
        sample = results[0]
        for key, value in sample.items():
            print(f"  {key}: {value}")
    
    # Show category breakdown
    categories = {}
    for result in results:
        cat = result.get('category', 'Unknown')
        categories[cat] = categories.get(cat, 0) + 1
    
    print(f"\nCategory breakdown:")
    for cat, count in categories.items():
        print(f"  {cat}: {count}")

if __name__ == "__main__":
    main()
