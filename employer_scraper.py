#!/usr/bin/env python3
"""
Union Portal Employer Data Scraper
Scrapes business directories and company websites to gather employer information
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import csv
from urllib.parse import urljoin, urlparse
import re
from typing import Dict, List, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EmployerScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.scraped_data = []
        
    def clean_text(self, text: str) -> str:
        """Clean and normalize text data"""
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text.strip())
    
    def extract_phone(self, text: str) -> str:
        """Extract phone number from text"""
        phone_pattern = r'(\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4})'
        match = re.search(phone_pattern, text)
        return match.group(1) if match else ""
    
    def extract_email(self, text: str) -> str:
        """Extract email from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(email_pattern, text)
        return match.group(0) if match else ""
    
    def scrape_business_directory(self, url: str) -> List[Dict]:
        """Scrape business directory for employer information"""
        logger.info(f"Scraping business directory: {url}")
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            employers = []
            
            # Common business directory selectors (adjust based on specific site)
            business_listings = soup.find_all(['div', 'article', 'li'], class_=re.compile(r'business|company|listing|result'))
            
            for listing in business_listings:
                employer_data = self.extract_employer_from_listing(listing)
                if employer_data:
                    employers.append(employer_data)
            
            logger.info(f"Found {len(employers)} employers")
            return employers
            
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return []
    
    def extract_employer_from_listing(self, listing) -> Optional[Dict]:
        """Extract employer data from a business listing"""
        try:
            # Extract business name
            name_element = listing.find(['h1', 'h2', 'h3', 'h4'], class_=re.compile(r'name|title|business'))
            if not name_element:
                name_element = listing.find('a', class_=re.compile(r'name|title|business'))
            
            business_name = self.clean_text(name_element.get_text()) if name_element else ""
            
            if not business_name:
                return None
            
            # Extract address
            address_element = listing.find(['div', 'span', 'p'], class_=re.compile(r'address|location'))
            address = self.clean_text(address_element.get_text()) if address_element else ""
            
            # Extract phone
            phone_element = listing.find(['div', 'span', 'a'], class_=re.compile(r'phone|tel'))
            phone = self.extract_phone(phone_element.get_text()) if phone_element else ""
            
            # Extract website
            website_element = listing.find('a', href=re.compile(r'http'))
            website = website_element.get('href') if website_element else ""
            
            # Extract email
            email_element = listing.find(['a', 'span'], href=re.compile(r'mailto:'))
            email = email_element.get('href').replace('mailto:', '') if email_element else ""
            
            # Extract industry/category
            category_element = listing.find(['div', 'span'], class_=re.compile(r'category|industry|type'))
            category = self.clean_text(category_element.get_text()) if category_element else ""
            
            employer_data = {
                'name': business_name,
                'legalName': business_name,
                'address': address,
                'workPhone': phone,
                'faxPhone': '',
                'website': website if website else 'no website...',
                'contactPerson': '',
                'contactPhone': 'NO PHONE NUMBER',
                'contactEmail': 'NO EMAIL',
                'active': True,
                'category': category,
                'source': 'business_directory'
            }
            
            return employer_data
            
        except Exception as e:
            logger.error(f"Error extracting employer data: {e}")
            return None
    
    def scrape_company_website(self, website_url: str) -> Dict:
        """Scrape individual company website for detailed information"""
        logger.info(f"Scraping company website: {website_url}")
        
        try:
            response = self.session.get(website_url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract company name from title or h1
            title_element = soup.find('title')
            company_name = self.clean_text(title_element.get_text()) if title_element else ""
            
            # Extract contact information
            contact_info = self.extract_contact_info(soup)
            
            # Extract about/description
            about_element = soup.find(['div', 'section'], class_=re.compile(r'about|description|intro'))
            about_text = self.clean_text(about_element.get_text()) if about_element else ""
            
            return {
                'company_name': company_name,
                'contact_info': contact_info,
                'about': about_text,
                'website_url': website_url
            }
            
        except Exception as e:
            logger.error(f"Error scraping company website {website_url}: {e}")
            return {}
    
    def extract_contact_info(self, soup) -> Dict:
        """Extract contact information from company website"""
        contact_info = {
            'phone': '',
            'email': '',
            'address': '',
            'contact_person': ''
        }
        
        # Look for contact sections
        contact_sections = soup.find_all(['div', 'section'], class_=re.compile(r'contact|info'))
        
        for section in contact_sections:
            text = section.get_text()
            
            # Extract phone
            if not contact_info['phone']:
                phone = self.extract_phone(text)
                if phone:
                    contact_info['phone'] = phone
            
            # Extract email
            if not contact_info['email']:
                email = self.extract_email(text)
                if email:
                    contact_info['email'] = email
        
        # Look for contact forms or specific contact elements
        contact_forms = soup.find_all('form', class_=re.compile(r'contact'))
        for form in contact_forms:
            # Extract contact person from form
            person_input = form.find('input', {'name': re.compile(r'name|person|contact')})
            if person_input:
                contact_info['contact_person'] = person_input.get('placeholder', '')
        
        return contact_info
    
    def scrape_google_business(self, search_term: str, location: str = "") -> List[Dict]:
        """Scrape Google Business listings (Note: This is for educational purposes)"""
        logger.info(f"Searching for: {search_term} in {location}")
        
        # Note: Google has anti-scraping measures, this is a simplified example
        search_url = f"https://www.google.com/search?q={search_term}+{location}+business"
        
        try:
            response = self.session.get(search_url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # This is a basic example - Google's structure changes frequently
            # In practice, you'd need more sophisticated scraping techniques
            
            employers = []
            business_results = soup.find_all('div', class_='g')  # Google search result containers
            
            for result in business_results:
                # Extract business information from search results
                title_element = result.find('h3')
                if title_element:
                    business_name = self.clean_text(title_element.get_text())
                    
                    # Extract snippet for additional info
                    snippet_element = result.find('span', class_='st')
                    snippet = self.clean_text(snippet_element.get_text()) if snippet_element else ""
                    
                    phone = self.extract_phone(snippet)
                    email = self.extract_email(snippet)
                    
                    employer_data = {
                        'name': business_name,
                        'legalName': business_name,
                        'address': snippet,  # Often contains address info
                        'workPhone': phone,
                        'faxPhone': '',
                        'website': 'no website...',
                        'contactPerson': '',
                        'contactPhone': 'NO PHONE NUMBER',
                        'contactEmail': email if email else 'NO EMAIL',
                        'active': True,
                        'category': search_term,
                        'source': 'google_search'
                    }
                    
                    employers.append(employer_data)
            
            return employers
            
        except Exception as e:
            logger.error(f"Error scraping Google search: {e}")
            return []
    
    def save_to_json(self, filename: str = "scraped_employers.json"):
        """Save scraped data to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.scraped_data, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved {len(self.scraped_data)} employers to {filename}")
    
    def save_to_csv(self, filename: str = "scraped_employers.csv"):
        """Save scraped data to CSV file"""
        if not self.scraped_data:
            logger.warning("No data to save")
            return
        
        fieldnames = self.scraped_data[0].keys()
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.scraped_data)
        logger.info(f"Saved {len(self.scraped_data)} employers to {filename}")
    
    def run_scraping_session(self, sources: List[str]):
        """Run a complete scraping session"""
        logger.info("Starting employer data scraping session")
        
        for source in sources:
            logger.info(f"Processing source: {source}")
            
            if source.startswith('http'):
                # Direct URL scraping
                employers = self.scrape_business_directory(source)
                self.scraped_data.extend(employers)
            else:
                # Google search scraping
                employers = self.scrape_google_business(source)
                self.scraped_data.extend(employers)
            
            # Be respectful - add delay between requests
            time.sleep(2)
        
        # Remove duplicates based on business name
        unique_employers = []
        seen_names = set()
        
        for employer in self.scraped_data:
            if employer['name'] not in seen_names:
                unique_employers.append(employer)
                seen_names.add(employer['name'])
        
        self.scraped_data = unique_employers
        logger.info(f"Scraping complete. Found {len(self.scraped_data)} unique employers")

def main():
    """Main function to run the scraper"""
    scraper = EmployerScraper()
    
    # Define sources to scrape
    sources = [
        # Add business directory URLs here
        # Example: "https://www.yellowpages.ca/search/si/1/construction/Toronto+ON",
        # Example: "https://www.yelp.ca/search?find_desc=construction+companies&find_loc=Toronto",
        
        # Or search terms for Google Business
        "construction companies Toronto",
        "electrical contractors Toronto",
        "plumbing companies Toronto",
        "roofing companies Toronto"
    ]
    
    # Run scraping session
    scraper.run_scraping_session(sources)
    
    # Save results
    scraper.save_to_json("union_portal_employers.json")
    scraper.save_to_csv("union_portal_employers.csv")
    
    # Print summary
    print(f"\nScraping Summary:")
    print(f"Total employers found: {len(scraper.scraped_data)}")
    
    # Show sample data
    if scraper.scraped_data:
        print(f"\nSample employer data:")
        sample = scraper.scraped_data[0]
        for key, value in sample.items():
            print(f"  {key}: {value}")

if __name__ == "__main__":
    main()
