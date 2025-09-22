#!/usr/bin/env python3
"""
Union Portal Employer Data Importer
Imports scraped employer data into the union portal system
"""

import json
import csv
import re
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class EmployerImporter:
    def __init__(self):
        self.imported_employers = []
        
    def load_scraped_data(self, json_file: str) -> List[Dict]:
        """Load scraped data from JSON file"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"Loaded {len(data)} employers from {json_file}")
            return data
        except Exception as e:
            logger.error(f"Error loading {json_file}: {e}")
            return []
    
    def clean_and_validate_data(self, employers: List[Dict]) -> List[Dict]:
        """Clean and validate employer data"""
        cleaned_employers = []
        
        for employer in employers:
            # Clean business name
            name = employer.get('name', '').strip()
            if not name:
                continue
            
            # Clean address
            address = employer.get('address', '').strip()
            
            # Clean and validate phone
            phone = employer.get('workPhone', '')
            if phone and phone != 'NO PHONE NUMBER':
                # Remove non-digit characters except + at start
                phone = re.sub(r'[^\d+]', '', phone)
                if len(phone) < 10:  # Too short to be a valid phone
                    phone = 'NO PHONE NUMBER'
                else:
                    # Format phone number
                    if phone.startswith('1') and len(phone) == 11:
                        phone = f"({phone[1:4]}) {phone[4:7]}-{phone[7:]}"
                    elif len(phone) == 10:
                        phone = f"({phone[:3]}) {phone[3:6]}-{phone[6:]}"
            else:
                phone = 'NO PHONE NUMBER'
            
            # Clean website
            website = employer.get('website', '').strip()
            if not website or website == 'no website...':
                website = 'no website...'
            elif not website.startswith('http'):
                website = f"https://{website}"
            
            # Clean category/industry
            category = employer.get('category', '').strip()
            
            # Generate unique ID
            employer_id = self.generate_employer_id(name)
            
            cleaned_employer = {
                'id': employer_id,
                'name': name,
                'legalName': name,
                'address': address,
                'workPhone': phone,
                'faxPhone': '',
                'website': website,
                'contactPerson': '',
                'contactPhone': 'NO PHONE NUMBER',
                'contactEmail': 'NO EMAIL',
                'active': True,
                'category': category,
                'source': employer.get('source', 'scraped'),
                'members': [],
                'payments': [],
                'layoffs': [],
                'jobSites': []
            }
            
            cleaned_employers.append(cleaned_employer)
        
        logger.info(f"Cleaned and validated {len(cleaned_employers)} employers")
        return cleaned_employers
    
    def generate_employer_id(self, name: str) -> str:
        """Generate a unique ID for the employer"""
        # Convert name to lowercase, replace spaces and special chars with hyphens
        id_name = re.sub(r'[^\w\s]', '', name.lower())
        id_name = re.sub(r'\s+', '-', id_name)
        return id_name[:50]  # Limit length
    
    def remove_duplicates(self, employers: List[Dict]) -> List[Dict]:
        """Remove duplicate employers based on name and address"""
        seen = set()
        unique_employers = []
        
        for employer in employers:
            # Create a key based on name and address
            key = (employer['name'].lower().strip(), employer['address'].lower().strip())
            
            if key not in seen:
                unique_employers.append(employer)
                seen.add(key)
            else:
                logger.info(f"Duplicate found: {employer['name']}")
        
        logger.info(f"Removed {len(employers) - len(unique_employers)} duplicates")
        return unique_employers
    
    def export_to_union_portal_format(self, employers: List[Dict], output_file: str):
        """Export employers in the format expected by the union portal"""
        union_portal_data = {}
        
        for employer in employers:
            union_portal_data[employer['id']] = {
                'name': employer['name'],
                'legalName': employer['legalName'],
                'address': employer['address'],
                'workPhone': employer['workPhone'],
                'faxPhone': employer['faxPhone'],
                'website': employer['website'],
                'contactPerson': employer['contactPerson'],
                'contactPhone': employer['contactPhone'],
                'contactEmail': employer['contactEmail'],
                'active': employer['active'],
                'members': employer['members'],
                'payments': employer['payments'],
                'layoffs': employer['layoffs'],
                'jobSites': employer['jobSites']
            }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(union_portal_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported {len(employers)} employers to {output_file}")
    
    def generate_employers_list_html(self, employers: List[Dict], output_file: str):
        """Generate HTML for the employers list page with new employers"""
        html_content = f"""
<!-- Auto-generated employer data from scraping -->
<script>
const scrapedEmployers = {json.dumps(employers, indent=2, ensure_ascii=False)};

// Add scraped employers to existing data
const existingEmployers = [
  {{ id: 'ontario-ltd', name: 'ONTARIO LTD. (JASON DODDS)' }},
  {{ id: 'abc-roofing', name: 'ABC ROOFING' }},
  {{ id: 'xyz-sheet', name: 'XYZ SHEET METAL' }},
  {{ id: '404-metal', name: '404 METAL PRODUCTS INC.' }}
];

// Combine existing and scraped employers
const allEmployers = [...existingEmployers, ...scrapedEmployers];

// Function to populate employers list
function populateEmployersList() {{
  const employersList = document.querySelector('.employers-list');
  if (!employersList) return;
  
  employersList.innerHTML = '';
  
  allEmployers.forEach(employer => {{
    const employerItem = document.createElement('div');
    employerItem.className = 'employer-item';
    employerItem.onclick = () => selectEmployer('${{employer.id}}');
    
    const employerName = document.createElement('div');
    employerName.className = 'employer-name';
    employerName.textContent = employer.name;
    
    employerItem.appendChild(employerName);
    employersList.appendChild(employerItem);
  }});
  
  // Update count
  const countElement = document.querySelector('.employer-count');
  if (countElement) {{
    countElement.textContent = `${{allEmployers.length}} Employers`;
  }}
}}

// Call when page loads
document.addEventListener('DOMContentLoaded', populateEmployersList);
</script>
"""
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"Generated employers list HTML in {output_file}")
    
    def create_import_summary(self, employers: List[Dict], output_file: str):
        """Create a summary of imported employers"""
        summary = {
            'total_employers': len(employers),
            'categories': {},
            'locations': {},
            'sources': {},
            'contact_info_stats': {
                'with_phone': 0,
                'with_website': 0,
                'with_email': 0
            }
        }
        
        for employer in employers:
            # Count by category
            category = employer.get('category', 'Unknown')
            summary['categories'][category] = summary['categories'].get(category, 0) + 1
            
            # Count by source
            source = employer.get('source', 'Unknown')
            summary['sources'][source] = summary['sources'].get(source, 0) + 1
            
            # Extract location from address
            address = employer.get('address', '')
            if address:
                # Simple location extraction (first part of address)
                location_parts = address.split(',')
                if len(location_parts) > 1:
                    location = location_parts[-1].strip()
                    summary['locations'][location] = summary['locations'].get(location, 0) + 1
            
            # Count contact information
            if employer.get('workPhone') and employer['workPhone'] != 'NO PHONE NUMBER':
                summary['contact_info_stats']['with_phone'] += 1
            
            if employer.get('website') and employer['website'] != 'no website...':
                summary['contact_info_stats']['with_website'] += 1
            
            if employer.get('contactEmail') and employer['contactEmail'] != 'NO EMAIL':
                summary['contact_info_stats']['with_email'] += 1
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Created import summary in {output_file}")
        
        # Print summary to console
        print(f"\nImport Summary:")
        print(f"Total employers: {summary['total_employers']}")
        print(f"\nCategories:")
        for cat, count in summary['categories'].items():
            print(f"  {cat}: {count}")
        
        print(f"\nContact Information:")
        print(f"  With phone: {summary['contact_info_stats']['with_phone']}")
        print(f"  With website: {summary['contact_info_stats']['with_website']}")
        print(f"  With email: {summary['contact_info_stats']['with_email']}")

def main():
    """Main function to import scraped employer data"""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    importer = EmployerImporter()
    
    # Load scraped data
    scraped_data = importer.load_scraped_data('yellow_pages_employers.json')
    
    if not scraped_data:
        print("No scraped data found. Please run the scraper first.")
        return
    
    # Clean and validate data
    cleaned_employers = importer.clean_and_validate_data(scraped_data)
    
    # Remove duplicates
    unique_employers = importer.remove_duplicates(cleaned_employers)
    
    # Export to union portal format
    importer.export_to_union_portal_format(unique_employers, 'union_portal_employers_import.json')
    
    # Generate HTML for employers list
    importer.generate_employers_list_html(unique_employers, 'employers_list_update.html')
    
    # Create import summary
    importer.create_import_summary(unique_employers, 'import_summary.json')
    
    print(f"\nImport complete! {len(unique_employers)} employers ready for union portal.")

if __name__ == "__main__":
    main()
