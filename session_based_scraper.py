#!/usr/bin/env python3
"""
Session-based Local 30 scraper using your existing login session
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime

def scrape_with_your_session():
    print("🚀 Session-Based Local 30 Scraper")
    print("=" * 50)
    print("📋 This method uses your existing login session")
    print("🔐 Make sure you're logged into the Local 30 portal in your browser")
    print()
    
    # Your existing cookies (these should work since you're already logged in)
    cookies = "ezclientid=7bc7481b-1e1f-4167-abf9-a18aafa9a43d; eztoken=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJuYW1lIjoiRHVlcyBBZG1pbiIsInJwaWQiOiJMMzBWM0RVRS1TQURNLU41ODItNTU1NS1EQzdFOTU2NDE3M0UiLCJscGlkIjoiRkIwMjA1MUItQ0U5Ri00M0JELThGREQtODU2MDg2MkE0Qzg0IiwidWlkIjoiWWRiUHIwbEt0NlF5SjFKRURNanNJU2JPcHR6MSIsImVtYWlsIjoiZHVlc0BzbXdpYS1sMzAuY29tIiwibmJmIjoxNzU4NDcyNzA0LCJleHAiOjE3NTkwNzc1MDQsImlhdCI6MTc1ODQ3MjcwNH0.ODGGpzivQp99LBopMEgz1RG0z9_P4KNtKVq6kQGkPLY; tawkconnectiontime=0; twk_uuid_5f34083d4c7806354da5d89b=%7B%22uuid%22%3A%221.PUuTyverlzDxOMwKbaJ4kCwuwWhiLXCzMkkOQZ98fMAq8nufkSYatGd055KGECYhftoAmUcXKgf56QhZa3KMxLv3yYHMPzdC4nnCYdkHQwjWTUVjM%22%2C%22version%22%3A3%2C%22domain%22%3A%22goedge.ca%22%2C%22ts%22%3A1758472712195%7D"
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Referer': 'https://local30.goedge.ca/portal/L30V3DUE-SADM-N582-5555-DC7E9564173E/employment',
    })
    
    # Set cookies
    for cookie in cookies.split(';'):
        if '=' in cookie.strip():
            name, value = cookie.strip().split('=', 1)
            session.cookies.set(name.strip(), value.strip())
    
    print("✅ Cookies set from your session")
    
    # Try to access the employment page
    employment_url = "https://local30.goedge.ca/portal/L30V3DUE-SADM-N582-5555-DC7E9564173E/employment"
    
    try:
        print(f"🌐 Accessing: {employment_url}")
        response = session.get(employment_url, timeout=15)
        
        print(f"📊 Status Code: {response.status_code}")
        print(f"📏 Content Length: {len(response.content)}")
        
        if response.status_code == 200:
            # Save the full page content for inspection
            with open('local30_page_content.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            print("💾 Saved page content to local30_page_content.html")
            
            # Parse the content
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for any JavaScript that might contain employer data
            scripts = soup.find_all('script')
            employers = []
            
            print(f"🔍 Found {len(scripts)} script tags")
            
            for i, script in enumerate(scripts):
                if script.string:
                    script_content = script.string
                    
                    # Look for large arrays or objects that might contain employer data
                    if 'employer' in script_content.lower() or 'company' in script_content.lower():
                        print(f"📄 Script {i+1} contains employer/company data")
                        
                        # Save this script for inspection
                        with open(f'local30_script_{i+1}.js', 'w', encoding='utf-8') as f:
                            f.write(script_content)
                        
                        # Try to extract JSON arrays
                        json_patterns = [
                            r'\[[\s\S]*?\{[\s\S]*?"name"[\s\S]*?\}[\s\S]*?\]',
                            r'\{[\s\S]*?"employers"[\s\S]*?:[\s\S]*?\[[\s\S]*?\]',
                            r'var\s+\w+.*?=.*?\[[\s\S]*?\{[\s\S]*?"name"[\s\S]*?\}[\s\S]*?\]',
                        ]
                        
                        for pattern in json_patterns:
                            matches = re.findall(pattern, script_content, re.IGNORECASE)
                            for match in matches:
                                try:
                                    data = json.loads(match)
                                    if isinstance(data, list) and len(data) > 10:
                                        print(f"✅ Found JSON array with {len(data)} items in script {i+1}")
                                        employers.extend(data)
                                except:
                                    pass
            
            # If no JSON data found, try to extract from HTML
            if not employers:
                print("🔍 No JSON data found, trying HTML extraction...")
                employers = extract_employers_from_html(soup)
            
            if employers:
                # Process the data
                processed_employers = process_employer_data(employers)
                
                # Save the data
                with open('local30_employers_session.json', 'w', encoding='utf-8') as f:
                    json.dump(processed_employers, f, indent=2, ensure_ascii=False)
                
                print(f"💾 Saved {len(processed_employers)} employers to local30_employers_session.json")
                
                # Show sample
                print(f"\n📋 Sample employers:")
                for i, emp in enumerate(processed_employers[:10]):
                    name = emp.get('name', emp.get('companyName', emp.get('businessName', 'Unknown')))
                    print(f"   {i+1}. {name}")
                
                return processed_employers
            else:
                print("❌ No employer data found in the page")
                print("📁 Check the saved files:")
                print("   - local30_page_content.html (full page)")
                print("   - local30_script_*.js (individual scripts)")
                return []
        else:
            print(f"❌ Failed to access page. Status: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def extract_employers_from_html(soup):
    """Extract employers from HTML content"""
    employers = []
    
    # Look for any elements that might contain employer names
    all_elements = soup.find_all(['div', 'span', 'p', 'td', 'li', 'a'])
    
    for element in all_elements:
        text = element.get_text(strip=True)
        
        # Check if this looks like a company name
        if (text and 
            len(text) > 5 and 
            len(text) < 100 and 
            not text.isdigit() and 
            ('ONTARIO' in text or 'INC' in text or 'LTD' in text or 'CORP' in text)):
            
            # Look for company-like patterns
            if (re.search(r'[A-Z][a-z]+.*(?:Inc|LLC|Ltd|Corp|Company|Co\.?|Construction|Electric|Plumbing|Roofing)', text) or
                re.search(r'^[A-Z][a-zA-Z\s&]{5,50}$', text)):
                
                employers.append({
                    'name': text,
                    'legalName': text,
                    'phone': 'NO PHONE NUMBER',
                    'email': 'NO EMAIL',
                    'status': 'Active',
                    'active': True,
                    'source': 'local30_html_extraction',
                    'scraped_at': datetime.now().isoformat()
                })
    
    # Remove duplicates
    seen_names = set()
    unique_employers = []
    for emp in employers:
        if emp['name'] not in seen_names:
            seen_names.add(emp['name'])
            unique_employers.append(emp)
    
    return unique_employers

def process_employer_data(raw_employers):
    """Process and clean the raw employer data"""
    processed = []
    
    for i, emp in enumerate(raw_employers, 1):
        if isinstance(emp, str):
            name = emp.strip()
            contact_person = ''
        elif isinstance(emp, dict):
            name = (emp.get('name') or 
                   emp.get('companyName') or 
                   emp.get('businessName') or 
                   emp.get('company') or 
                   emp.get('business') or 
                   str(emp))
            
            contact_person = (emp.get('contactPerson') or 
                            emp.get('contact') or 
                            emp.get('manager') or 
                            emp.get('owner') or 
                            '')
        else:
            name = str(emp)
            contact_person = ''
        
        if name:
            # Extract company name and contact person if in parentheses
            name_match = re.match(r'^([^(]+)(?:\s*\(([^)]+)\))?', name)
            if name_match:
                company_name = name_match.group(1).strip()
                if not contact_person:
                    contact_person = name_match.group(2).strip() if name_match.group(2) else ''
            else:
                company_name = name.strip()
            
            is_dormant = 'DORMANT' in company_name.upper()
            
            processed_employer = {
                'id': f"emp_{i:04d}",
                'name': company_name,
                'legalName': company_name,
                'contactPerson': contact_person,
                'phone': emp.get('phone', 'NO PHONE NUMBER') if isinstance(emp, dict) else 'NO PHONE NUMBER',
                'email': emp.get('email', 'NO EMAIL') if isinstance(emp, dict) else 'NO EMAIL',
                'status': 'Inactive' if is_dormant else 'Active',
                'active': not is_dormant,
                'source': 'local30_session_scrape',
                'scraped_at': datetime.now().isoformat(),
                'originalData': emp
            }
            
            processed.append(processed_employer)
    
    return processed

def main():
    employers = scrape_with_your_session()
    
    if employers:
        print(f"\n🎉 SUCCESS!")
        print(f"📊 Found {len(employers)} employers")
        print(f"📁 Files created:")
        print(f"   - local30_employers_session.json")
        print(f"   - local30_page_content.html")
        print(f"   - local30_script_*.js files")
    else:
        print("\n❌ No employers found")

if __name__ == "__main__":
    main()
