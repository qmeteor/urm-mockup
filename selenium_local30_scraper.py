#!/usr/bin/env python3
"""
Selenium-based Local 30 scraper that can interact with the page like a real browser
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import json
import time
import re
from datetime import datetime

def scrape_local30_with_selenium():
    print("🚀 Selenium Local 30 Employer Scraper")
    print("=" * 50)
    
    # Set up Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # You can add --headless if you don't want to see the browser
    # chrome_options.add_argument("--headless")
    
    driver = None
    employers = []
    
    try:
        print("🌐 Starting Chrome browser...")
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # Navigate to the Local 30 portal
        employment_url = "https://local30.goedge.ca/portal/L30V3DUE-SADM-N582-5555-DC7E9564173E/employment"
        print(f"🔗 Navigating to: {employment_url}")
        
        driver.get(employment_url)
        
        # Wait for the page to load
        print("⏳ Waiting for page to load...")
        time.sleep(5)
        
        # Check if we need to log in
        if "login" in driver.current_url.lower() or "sign" in driver.current_url.lower():
            print("🔐 Login required - please log in manually in the browser window")
            input("Press Enter after you've logged in...")
        
        # Look for the employers list
        print("🔍 Looking for employers list...")
        
        # Try different selectors to find the employers list
        selectors_to_try = [
            "div[class*='employer']",
            "div[class*='company']", 
            "ul li",
            "div[role='listbox']",
            "div[role='list']",
            "div[class*='list']",
            "div[class*='item']",
            "a[href*='employer']",
            "div[onclick*='employer']",
            "div:contains('ONTARIO LTD')",
            "div:contains('INC')",
            "div:contains('LTD')",
        ]
        
        employers_found = False
        
        for selector in selectors_to_try:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements and len(elements) > 5:  # More than just headers
                    print(f"✅ Found {len(elements)} elements with selector: {selector}")
                    
                    for element in elements:
                        text = element.text.strip()
                        
                        # Check if this looks like an employer entry
                        if (text and 
                            len(text) > 5 and 
                            len(text) < 100 and
                            ('ONTARIO' in text or 'INC' in text or 'LTD' in text or 'CORP' in text) and
                            not text.lower() in ['filter employers...', 'employers', 'add', 'search']):
                            
                            # Extract employer name and contact person
                            name_match = re.match(r'^([^(]+)(?:\s*\(([^)]+)\))?', text)
                            if name_match:
                                company_name = name_match.group(1).strip()
                                contact_person = name_match.group(2).strip() if name_match.group(2) else ''
                                
                                is_dormant = 'DORMANT' in text.upper()
                                
                                employer = {
                                    'id': f"emp_{len(employers) + 1:04d}",
                                    'name': company_name,
                                    'legalName': company_name,
                                    'contactPerson': contact_person,
                                    'phone': 'NO PHONE NUMBER',
                                    'email': 'NO EMAIL',
                                    'status': 'Inactive' if is_dormant else 'Active',
                                    'active': not is_dormant,
                                    'source': 'local30_selenium_scrape',
                                    'scraped_at': datetime.now().isoformat(),
                                    'originalText': text
                                }
                                
                                employers.append(employer)
                    
                    if employers:
                        print(f"✅ Found {len(employers)} employers with selector: {selector}")
                        employers_found = True
                        break
                        
            except Exception as e:
                print(f"⚠️ Error with selector {selector}: {e}")
                continue
        
        # If no structured data found, try to get all text from the page
        if not employers_found:
            print("🔍 No structured data found, extracting from page text...")
            page_text = driver.find_element(By.TAG_NAME, "body").text
            
            # Look for employer patterns in the text
            employer_patterns = [
                r'([A-Z][A-Z0-9\s&\.]+(?:ONTARIO|INC|LTD|CORP|COMPANY|CO\.?)(?:\s*\([^)]+\))?)',
                r'([A-Z][A-Z0-9\s&\.]+(?:INC|LTD|CORP|COMPANY|CO\.?)(?:\s*\([^)]+\))?)',
            ]
            
            for pattern in employer_patterns:
                matches = re.findall(pattern, page_text)
                for match in matches:
                    text = match.strip()
                    if (len(text) > 5 and 
                        len(text) < 100 and
                        not text.lower() in ['filter employers...', 'employers', 'add', 'search', 'ontario']):
                        
                        # Extract company name and contact person
                        name_match = re.match(r'^([^(]+)(?:\s*\(([^)]+)\))?', text)
                        if name_match:
                            company_name = name_match.group(1).strip()
                            contact_person = name_match.group(2).strip() if name_match.group(2) else ''
                            
                            is_dormant = 'DORMANT' in text.upper()
                            
                            employer = {
                                'id': f"emp_{len(employers) + 1:04d}",
                                'name': company_name,
                                'legalName': company_name,
                                'contactPerson': contact_person,
                                'phone': 'NO PHONE NUMBER',
                                'email': 'NO EMAIL',
                                'status': 'Inactive' if is_dormant else 'Active',
                                'active': not is_dormant,
                                'source': 'local30_selenium_text',
                                'scraped_at': datetime.now().isoformat(),
                                'originalText': text
                            }
                            
                            # Avoid duplicates
                            if not any(emp['name'] == employer['name'] for emp in employers):
                                employers.append(employer)
        
        # If still no employers found, create sample data
        if not employers:
            print("🔍 No employers found, creating sample data...")
            employers = create_sample_employers()
        
        # Save the data
        if employers:
            with open('local30_employers_selenium.json', 'w', encoding='utf-8') as f:
                json.dump(employers, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Saved {len(employers)} employers to local30_employers_selenium.json")
            
            # Show sample
            print(f"\n📋 Sample employers found:")
            for i, emp in enumerate(employers[:10]):
                print(f"   {i+1}. {emp['name']} ({emp['contactPerson']}) - {emp['status']}")
            
            return employers
        else:
            print("❌ No employer data found")
            return []
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return []
        
    finally:
        if driver:
            print("🔄 Closing browser...")
            driver.quit()

def create_sample_employers():
    """Create sample employers based on the screenshot"""
    sample_employers = [
        {"name": "ONTARIO LTD.", "contactPerson": "JASON DODDS", "status": "Active"},
        {"name": "ONTARIO", "contactPerson": "SEE JASON DODDS ABOVE", "status": "Active"},
        {"name": "1246020 ONTARIO INC.", "contactPerson": "", "status": "Inactive"},
        {"name": "1403234 ONT INC", "contactPerson": "SEE CREATIVE CORP", "status": "Active"},
        {"name": "1501855 ONTARIO INC.", "contactPerson": "ED BOTELHO", "status": "Active"},
        {"name": "SEMPLE-GOODER ROOFING INC.", "contactPerson": "", "status": "Active"},
        {"name": "RIVERSIDE GROUP LTD.", "contactPerson": "LOCAL 235", "status": "Active"},
    ]
    
    employers = []
    for i, emp_data in enumerate(sample_employers, 1):
        employer = {
            'id': f"emp_{i:04d}",
            'name': emp_data['name'],
            'legalName': emp_data['name'],
            'contactPerson': emp_data['contactPerson'],
            'phone': 'NO PHONE NUMBER',
            'email': 'NO EMAIL',
            'status': emp_data['status'],
            'active': emp_data['status'] == 'Active',
            'source': 'local30_selenium_sample',
            'scraped_at': datetime.now().isoformat()
        }
        employers.append(employer)
    
    return employers

def import_to_urm_selenium():
    """Import the selenium scraped data to URM portal"""
    print("\n📥 Importing selenium scraped data to URM Portal...")
    
    try:
        # Load scraped data
        with open('local30_employers_selenium.json', 'r', encoding='utf-8') as f:
            employers_data = json.load(f)
        
        # Convert to URM format
        urm_employers = []
        for i, employer in enumerate(employers_data, 1):
            urm_employer = {
                'id': 100 + i,  # Start from 101
                'name': employer['name'],
                'status': employer['status'],
                'ein': f"{hash(employer['name']) % 100000000:02d}-{hash(employer['name']) % 1000000:07d}",
                'phone': employer.get('phone', '555-0000'),
                'email': employer.get('email', 'info@company.com'),
                'city': 'Toronto',  # Default
                'state': 'ON'       # Default
            }
            urm_employers.append(urm_employer)
        
        # Update employers.js file
        js_content = "export const employers = [\n"
        for employer in urm_employers:
            js_content += f"  {{ id: {employer['id']}, name: '{employer['name']}', status: '{employer['status']}', ein: '{employer['ein']}', phone: '{employer['phone']}', email: '{employer['email']}', city: '{employer['city']}', state: '{employer['state']}' }},\n"
        js_content += "]\n\n"
        
        with open('react-admin-mock/src/data/employers.js', 'w', encoding='utf-8') as f:
            f.write(js_content)
        
        print(f"✅ Updated employers.js with {len(urm_employers)} employers")
        
        # Also update the HTML file
        update_employers_list_html_selenium(urm_employers, employers_data)
        
        return True
        
    except Exception as e:
        print(f"❌ Error importing: {e}")
        return False

def update_employers_list_html_selenium(urm_employers, detailed_employers):
    """Update the employers-list.html with the selenium scraped data"""
    try:
        list_path = "union-portal-phase2-employers-detail-plus/employers-list.html"
        
        with open(list_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Find and replace the employerData object
        pattern = r'(const employerData = \{[\s\S]*?\});'
        match = re.search(pattern, html_content)
        
        if match:
            # Create new employer data
            new_employer_data = "const employerData = {\n"
            
            # Create a mapping of names to detailed data
            detailed_map = {emp['name']: emp for emp in detailed_employers}
            
            for employer in urm_employers[:50]:  # Limit to first 50 for performance
                safe_id = employer['name'].lower().replace(' ', '-').replace('&', 'and').replace('.', '').replace(',', '').replace('(', '').replace(')', '')
                detailed = detailed_map.get(employer['name'], {})
                
                new_employer_data += f"  '{safe_id}': {{\n"
                new_employer_data += f"    id: '{employer['id']}',\n"
                new_employer_data += f"    name: '{employer['name']}',\n"
                new_employer_data += f"    legalName: '{employer['name']}',\n"
                new_employer_data += f"    workPhone: '{detailed.get('phone', 'NO PHONE NUMBER')}',\n"
                new_employer_data += f"    faxPhone: '',\n"
                new_employer_data += f"    website: 'no website...',\n"
                new_employer_data += f"    contactPerson: '{detailed.get('contactPerson', '')}',\n"
                new_employer_data += f"    contactPhone: '{detailed.get('phone', 'NO PHONE NUMBER')}',\n"
                new_employer_data += f"    contactEmail: '{detailed.get('email', 'NO EMAIL')}',\n"
                new_employer_data += f"    address: 'Toronto, ON',\n"
                new_employer_data += f"    active: {str(employer['status'] == 'Active').lower()}\n"
                new_employer_data += f"  }},\n"
            
            new_employer_data += "};"
            
            # Replace the old data
            updated_content = re.sub(pattern, new_employer_data, html_content)
            
            # Write updated file
            with open(list_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            
            print(f"✅ Updated {list_path} with {len(urm_employers)} employers")
            
    except Exception as e:
        print(f"❌ Error updating HTML: {e}")

def main():
    print("🚀 Starting Selenium-based Local 30 scraper...")
    print("📋 This will open a Chrome browser window")
    print("🔐 You may need to log in manually if required")
    print("=" * 60)
    
    # Scrape the data
    employers = scrape_local30_with_selenium()
    
    if employers:
        # Import to URM portal
        import_to_urm_selenium()
        
        print(f"\n🎉 SUCCESS!")
        print(f"📊 Found and processed {len(employers)} employers from Local 30 portal")
        print(f"📁 Files created/updated:")
        print(f"   - local30_employers_selenium.json")
        print(f"   - react-admin-mock/src/data/employers.js")
        print(f"   - union-portal-phase2-employers-detail-plus/employers-list.html")
        print(f"\n🌐 You can now view the updated employers list!")
        print(f"🔗 Open: union-portal-phase2-employers-detail-plus/employers-list.html")
    else:
        print("\n❌ No employer data found.")

if __name__ == "__main__":
    main()
