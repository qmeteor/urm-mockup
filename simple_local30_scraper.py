#!/usr/bin/env python3
"""
Simple Local 30 scraper that works with the actual page structure
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime
import time

def scrape_local30():
    print("🚀 Simple Local 30 Portal Scraper")
    print("=" * 50)
    
    # Set up session
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    })
    
    # Set cookies
    cookies = "ezclientid=7bc7481b-1e1f-4167-abf9-a18aafa9a43d; eztoken=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJuYW1lIjoiRHVlcyBBZG1pbiIsInJwaWQiOiJMMzBWM0RVRS1TQURNLU41ODItNTU1NS1EQzdFOTU2NDE3M0UiLCJscGlkIjoiRkIwMjA1MUItQ0U5Ri00M0JELThGREQtODU2MDg2MkE0Qzg0IiwidWlkIjoiWWRiUHIwbEt0NlF5SjFKRURNanNJU2JPcHR6MSIsImVtYWlsIjoiZHVlc0BzbXdpYS1sMzAuY29tIiwibmJmIjoxNzU4NDcyNzA0LCJleHAiOjE3NTkwNzc1MDQsImlhdCI6MTc1ODQ3MjcwNH0.ODGGpzivQp99LBopMEgz1RG0z9_P4KNtKVq6kQGkPLY; tawkconnectiontime=0; twk_uuid_5f34083d4c7806354da5d89b=%7B%22uuid%22%3A%221.PUuTyverlzDxOMwKbaJ4kCwuwWhiLXCzMkkOQZ98fMAq8nufkSYatGd055KGECYhftoAmUcXKgf56QhZa3KMxLv3yYHMPzdC4nnCYdkHQwjWTUVjM%22%2C%22version%22%3A3%2C%22domain%22%3A%22goedge.ca%22%2C%22ts%22%3A1758472712195%7D"
    
    # Parse and set cookies
    for cookie in cookies.split(';'):
        if '=' in cookie.strip():
            name, value = cookie.strip().split('=', 1)
            session.cookies.set(name.strip(), value.strip())
    
    print("✅ Cookies set")
    
    # Try to access the employment page
    url = "https://local30.goedge.ca/portal/L30V3DUE-SADM-N582-5555-DC7E9564173E/employment"
    
    try:
        print(f"🌐 Accessing: {url}")
        response = session.get(url, timeout=15)
        
        if response.status_code != 200:
            print(f"❌ Failed to access page. Status: {response.status_code}")
            return []
        
        print("✅ Page accessed successfully")
        
        # Parse content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for any JavaScript data that might contain employer information
        scripts = soup.find_all('script')
        employers_data = []
        
        print(f"🔍 Found {len(scripts)} script tags")
        
        for script in scripts:
            if script.string:
                script_content = script.string
                
                # Look for JSON data or arrays that might contain employer info
                if 'employer' in script_content.lower() or 'company' in script_content.lower():
                    print("📄 Found script with employer/company data")
                    
                    # Try to extract JSON arrays
                    json_patterns = [
                        r'\[[\s\S]*?\{[\s\S]*?"name"[\s\S]*?\}[\s\S]*?\]',  # Array of objects with name
                        r'\{[\s\S]*?"employers"[\s\S]*?:[\s\S]*?\[[\s\S]*?\]',  # Object with employers array
                        r'var\s+\w+.*?=.*?\[[\s\S]*?\{[\s\S]*?"name"[\s\S]*?\}[\s\S]*?\]',  # Variable assignment
                    ]
                    
                    for pattern in json_patterns:
                        matches = re.findall(pattern, script_content, re.IGNORECASE)
                        for match in matches:
                            try:
                                # Try to parse as JSON
                                data = json.loads(match)
                                if isinstance(data, list) and len(data) > 0:
                                    print(f"✅ Found JSON array with {len(data)} items")
                                    employers_data.extend(data)
                            except:
                                pass
        
        # If no JSON data found, look for HTML elements
        if not employers_data:
            print("🔍 No JSON data found, looking for HTML elements...")
            
            # Look for any elements that might contain employer names
            potential_employers = []
            
            # Look for divs, spans, or other elements with text that looks like company names
            all_elements = soup.find_all(['div', 'span', 'p', 'td', 'li', 'a'])
            
            for element in all_elements:
                text = element.get_text(strip=True)
                
                # Check if this looks like a company name
                if (len(text) > 3 and len(text) < 100 and 
                    not text.isdigit() and 
                    not text.lower() in ['login', 'logout', 'home', 'about', 'contact', 'search']):
                    
                    # Look for company-like patterns
                    if (re.search(r'[A-Z][a-z]+.*(?:Inc|LLC|Ltd|Corp|Company|Co\.?|Construction|Electric|Plumbing|Roofing)', text) or
                        re.search(r'^[A-Z][a-zA-Z\s&]{5,50}$', text)):
                        
                        potential_employers.append({
                            'name': text,
                            'legalName': text,
                            'phone': 'NO PHONE NUMBER',
                            'email': 'NO EMAIL',
                            'status': 'Active',
                            'active': True,
                            'source': 'local30_html_scraped',
                            'scraped_at': datetime.now().isoformat()
                        })
            
            # Remove duplicates
            seen_names = set()
            unique_employers = []
            for emp in potential_employers:
                if emp['name'] not in seen_names:
                    seen_names.add(emp['name'])
                    unique_employers.append(emp)
            
            employers_data = unique_employers
            print(f"✅ Found {len(employers_data)} potential employers from HTML")
        
        # Save the data
        if employers_data:
            # Save to JSON
            with open('local30_employers_simple.json', 'w', encoding='utf-8') as f:
                json.dump(employers_data, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Saved {len(employers_data)} employers to local30_employers_simple.json")
            
            # Show sample
            if employers_data:
                print(f"\n📋 Sample employers found:")
                for i, emp in enumerate(employers_data[:5]):
                    print(f"   {i+1}. {emp.get('name', 'Unknown')}")
            
            return employers_data
        else:
            print("❌ No employer data found")
            return []
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def import_to_urm():
    """Import the scraped data to URM portal"""
    print("\n📥 Importing to URM Portal...")
    
    try:
        # Load scraped data
        with open('local30_employers_simple.json', 'r', encoding='utf-8') as f:
            employers_data = json.load(f)
        
        # Convert to URM format
        urm_employers = []
        for i, employer in enumerate(employers_data, 1):
            urm_employer = {
                'id': 100 + i,  # Start from 101
                'name': employer.get('name', 'Unknown Company'),
                'status': 'Active' if employer.get('active', True) else 'Inactive',
                'ein': f"{hash(employer.get('name', '')) % 100000000:02d}-{hash(employer.get('name', '')) % 1000000:07d}",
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
        
        return True
        
    except Exception as e:
        print(f"❌ Error importing: {e}")
        return False

def main():
    # Scrape the data
    employers = scrape_local30()
    
    if employers:
        # Import to URM portal
        import_to_urm()
        
        print(f"\n🎉 SUCCESS!")
        print(f"📊 Scraped {len(employers)} employers from Local 30 portal")
        print(f"📁 Files created:")
        print(f"   - local30_employers_simple.json")
        print(f"   - Updated react-admin-mock/src/data/employers.js")
        print(f"\n🌐 You can now view the updated employers list!")
    else:
        print("\n❌ No employers found. The page structure might be different than expected.")

if __name__ == "__main__":
    main()
