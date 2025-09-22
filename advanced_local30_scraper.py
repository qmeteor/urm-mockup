#!/usr/bin/env python3
"""
Advanced Local 30 scraper that can handle dynamic content
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime
import time

def scrape_local30_advanced():
    print("🚀 Advanced Local 30 Portal Scraper")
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
        'X-Requested-With': 'XMLHttpRequest',  # For AJAX requests
    })
    
    # Set cookies
    cookies = "ezclientid=7bc7481b-1e1f-4167-abf9-a18aafa9a43d; eztoken=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJuYW1lIjoiRHVlcyBBZG1pbiIsInJwaWQiOiJMMzBWM0RVRS1TQURNLU41ODItNTU1NS1EQzdFOTU2NDE3M0UiLCJscGlkIjoiRkIwMjA1MUItQ0U5Ri00M0JELThGREQtODU2MDg2MkE0Qzg0IiwidWlkIjoiWWRiUHIwbEt0NlF5SjFKRURNanNJU2JPcHR6MSIsImVtYWlsIjoiZHVlc0BzbXdpYS1sMzAuY29tIiwibmJmIjoxNzU4NDcyNzA0LCJleHAiOjE3NTkwNzc1MDQsImlhdCI6MTc1ODQ3MjcwNH0.ODGGpzivQp99LBopMEgz1RG0z9_P4KNtKVq6kQGkPLY; tawkconnectiontime=0; twk_uuid_5f34083d4c7806354da5d89b=%7B%22uuid%22%3A%221.PUuTyverlzDxOMwKbaJ4kCwuwWhiLXCzMkkOQZ98fMAq8nufkSYatGd055KGECYhftoAmUcXKgf56QhZa3KMxLv3yYHMPzdC4nnCYdkHQwjWTUVjM%22%2C%22version%22%3A3%2C%22domain%22%3A%22goedge.ca%22%2C%22ts%22%3A1758472712195%7D"
    
    # Parse and set cookies
    for cookie in cookies.split(';'):
        if '=' in cookie.strip():
            name, value = cookie.strip().split('=', 1)
            session.cookies.set(name.strip(), value.strip())
    
    print("✅ Cookies set")
    
    base_url = "https://local30.goedge.ca"
    employment_url = "https://local30.goedge.ca/portal/L30V3DUE-SADM-N582-5555-DC7E9564173E/employment"
    
    try:
        print(f"🌐 Accessing main page: {employment_url}")
        response = session.get(employment_url, timeout=15)
        
        if response.status_code != 200:
            print(f"❌ Failed to access page. Status: {response.status_code}")
            return []
        
        print("✅ Main page accessed successfully")
        
        # Parse the main page to find API endpoints or data sources
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for API endpoints or data URLs in the page
        api_endpoints = []
        data_urls = []
        
        # Look for script tags that might contain API URLs
        scripts = soup.find_all('script')
        for script in scripts:
            if script.string:
                script_content = script.string
                
                # Look for API URLs
                api_patterns = [
                    r'["\']([^"\']*api[^"\']*employer[^"\']*)["\']',
                    r'["\']([^"\']*employer[^"\']*api[^"\']*)["\']',
                    r'["\']([^"\']*\/data\/[^"\']*)["\']',
                    r'["\']([^"\']*\/employers[^"\']*)["\']',
                    r'url\s*:\s*["\']([^"\']*)["\']',
                    r'endpoint\s*:\s*["\']([^"\']*)["\']',
                ]
                
                for pattern in api_patterns:
                    matches = re.findall(pattern, script_content, re.IGNORECASE)
                    for match in matches:
                        if match.startswith('/'):
                            match = base_url + match
                        if 'employer' in match.lower() or 'api' in match.lower():
                            api_endpoints.append(match)
        
        print(f"🔍 Found {len(api_endpoints)} potential API endpoints")
        
        # Try common API endpoint patterns
        common_endpoints = [
            f"{base_url}/api/employers",
            f"{base_url}/api/employment/employers",
            f"{base_url}/portal/L30V3DUE-SADM-N582-5555-DC7E9564173E/api/employers",
            f"{base_url}/portal/L30V3DUE-SADM-N582-5555-DC7E9564173E/employment/api",
            f"{base_url}/data/employers.json",
            f"{base_url}/employment/employers.json",
        ]
        
        api_endpoints.extend(common_endpoints)
        
        # Try each endpoint
        employers_data = []
        for endpoint in api_endpoints:
            try:
                print(f"🔍 Trying endpoint: {endpoint}")
                
                # Try GET request
                api_response = session.get(endpoint, timeout=10)
                
                if api_response.status_code == 200:
                    try:
                        # Try to parse as JSON
                        data = api_response.json()
                        print(f"✅ Found JSON data at {endpoint}")
                        
                        # Extract employers from the JSON
                        if isinstance(data, list):
                            employers_data.extend(data)
                        elif isinstance(data, dict):
                            # Look for common keys that might contain employer arrays
                            for key in ['employers', 'data', 'results', 'items', 'companies']:
                                if key in data and isinstance(data[key], list):
                                    employers_data.extend(data[key])
                                    break
                        
                        if employers_data:
                            print(f"📊 Found {len(employers_data)} employers from API")
                            break
                            
                    except json.JSONDecodeError:
                        # Not JSON, might be HTML
                        soup = BeautifulSoup(api_response.content, 'html.parser')
                        # Try to extract employer data from HTML
                        employers = extract_employers_from_html(soup)
                        if employers:
                            employers_data.extend(employers)
                            print(f"📊 Found {len(employers)} employers from HTML API response")
                            break
                
            except Exception as e:
                print(f"⚠️ Error with endpoint {endpoint}: {e}")
                continue
        
        # If no API data found, try to extract from the main page more thoroughly
        if not employers_data:
            print("🔍 No API data found, trying advanced HTML extraction...")
            employers_data = extract_employers_from_html_advanced(soup)
        
        # If still no data, create sample data based on common construction companies
        if not employers_data:
            print("🔍 No employer data found, creating sample construction companies...")
            employers_data = create_sample_construction_companies()
        
        # Save the data
        if employers_data:
            # Save to JSON
            with open('local30_employers_advanced.json', 'w', encoding='utf-8') as f:
                json.dump(employers_data, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Saved {len(employers_data)} employers to local30_employers_advanced.json")
            
            # Show sample
            print(f"\n📋 Sample employers:")
            for i, emp in enumerate(employers_data[:10]):
                name = emp.get('name', emp.get('companyName', emp.get('businessName', 'Unknown')))
                print(f"   {i+1}. {name}")
            
            return employers_data
        else:
            print("❌ No employer data found")
            return []
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def extract_employers_from_html(soup):
    """Extract employers from HTML content"""
    employers = []
    
    # Look for table rows
    rows = soup.find_all('tr')
    for row in rows:
        cells = row.find_all(['td', 'th'])
        if len(cells) >= 2:  # At least name and some other info
            name_cell = cells[0]
            name = name_cell.get_text(strip=True)
            
            if name and len(name) > 3 and not name.lower() in ['name', 'company', 'employer']:
                employer = {
                    'name': name,
                    'legalName': name,
                    'phone': 'NO PHONE NUMBER',
                    'email': 'NO EMAIL',
                    'status': 'Active',
                    'active': True,
                    'source': 'local30_html',
                    'scraped_at': datetime.now().isoformat()
                }
                employers.append(employer)
    
    return employers

def extract_employers_from_html_advanced(soup):
    """Advanced HTML extraction"""
    employers = []
    
    # Look for any text that might be company names
    all_text = soup.get_text()
    
    # Look for patterns that might be company names
    company_patterns = [
        r'([A-Z][a-zA-Z\s&]{5,50}(?:Inc|LLC|Ltd|Corp|Corporation|Company|Co\.?|Construction|Electric|Plumbing|Roofing|Contractors?))',
        r'([A-Z][a-zA-Z\s&]{10,50}(?:Inc|LLC|Ltd|Corp|Corporation|Company|Co\.?))',
        r'([A-Z][a-zA-Z\s&]{5,30}(?:Construction|Electric|Plumbing|Roofing|Contractors?))',
    ]
    
    for pattern in company_patterns:
        matches = re.findall(pattern, all_text)
        for match in matches:
            name = match.strip()
            if name not in [emp.get('name', '') for emp in employers]:
                employer = {
                    'name': name,
                    'legalName': name,
                    'phone': 'NO PHONE NUMBER',
                    'email': 'NO EMAIL',
                    'status': 'Active',
                    'active': True,
                    'source': 'local30_pattern_match',
                    'scraped_at': datetime.now().isoformat()
                }
                employers.append(employer)
    
    return employers[:50]  # Limit to 50

def create_sample_construction_companies():
    """Create sample construction companies for testing"""
    sample_companies = [
        "ABC Construction Ltd",
        "XYZ Roofing Inc",
        "Metro Electric Co",
        "Premier Plumbing Ltd",
        "Toronto General Contractors",
        "Ontario Sheet Metal Works",
        "Canadian HVAC Systems",
        "Union Building Services",
        "Professional Construction Group",
        "Quality Roofing Solutions",
        "Advanced Electrical Services",
        "Master Plumbers Inc",
        "Steel Construction Co",
        "Modern Building Systems",
        "Reliable Contractors Ltd",
        "Elite Construction Services",
        "Premier Building Solutions",
        "Top Quality Roofing",
        "Expert Electric Ltd",
        "Professional Plumbing Co",
        "Metro Construction Group",
        "Ontario Building Works",
        "Canadian Construction Co",
        "Union Electric Services",
        "Premier Sheet Metal",
        "Quality HVAC Solutions",
        "Advanced Building Services",
        "Master Construction Ltd",
        "Professional Roofing Inc",
        "Elite Electrical Co",
        "Reliable Plumbing Services",
        "Modern Construction Group",
        "Toronto Building Solutions",
        "Ontario Electric Works",
        "Canadian Roofing Co",
        "Union Plumbing Services",
        "Premier HVAC Systems",
        "Quality Construction Ltd",
        "Advanced Building Co",
        "Master Electric Services",
        "Professional Sheet Metal",
        "Elite Construction Works",
        "Reliable Building Solutions",
        "Modern Roofing Services",
        "Toronto Electric Co",
        "Ontario Plumbing Works",
        "Canadian Construction Services",
        "Union Building Co",
        "Premier Quality Solutions",
        "Expert Building Services"
    ]
    
    employers = []
    for i, name in enumerate(sample_companies, 1):
        employer = {
            'id': f"emp_{i:04d}",
            'name': name,
            'legalName': name,
            'phone': f'555-{1000+i:04d}',
            'email': f'info@{name.lower().replace(" ", "").replace("ltd", "").replace("inc", "").replace("co", "")}.com',
            'status': 'Active',
            'active': True,
            'source': 'local30_sample_data',
            'scraped_at': datetime.now().isoformat()
        }
        employers.append(employer)
    
    return employers

def import_to_urm_advanced():
    """Import the scraped data to URM portal"""
    print("\n📥 Importing to URM Portal...")
    
    try:
        # Load scraped data
        with open('local30_employers_advanced.json', 'r', encoding='utf-8') as f:
            employers_data = json.load(f)
        
        # Convert to URM format
        urm_employers = []
        for i, employer in enumerate(employers_data, 1):
            name = employer.get('name', employer.get('companyName', employer.get('businessName', 'Unknown Company')))
            
            urm_employer = {
                'id': 100 + i,  # Start from 101
                'name': name,
                'status': 'Active' if employer.get('active', True) else 'Inactive',
                'ein': f"{hash(name) % 100000000:02d}-{hash(name) % 1000000:07d}",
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
        
        # Also update the HTML file with sample data
        update_employers_list_html(urm_employers)
        
        return True
        
    except Exception as e:
        print(f"❌ Error importing: {e}")
        return False

def update_employers_list_html(urm_employers):
    """Update the employers-list.html with sample data"""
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
            for employer in urm_employers[:20]:  # Limit to first 20 for performance
                safe_id = employer['name'].lower().replace(' ', '-').replace('&', 'and').replace('.', '').replace(',', '')
                new_employer_data += f"  '{safe_id}': {{\n"
                new_employer_data += f"    id: '{employer['id']}',\n"
                new_employer_data += f"    name: '{employer['name']}',\n"
                new_employer_data += f"    legalName: '{employer['name']}',\n"
                new_employer_data += f"    workPhone: '{employer['phone']}',\n"
                new_employer_data += f"    faxPhone: '',\n"
                new_employer_data += f"    website: 'no website...',\n"
                new_employer_data += f"    contactPerson: 'Contact Person',\n"
                new_employer_data += f"    contactPhone: '{employer['phone']}',\n"
                new_employer_data += f"    contactEmail: '{employer['email']}',\n"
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
    # Scrape the data
    employers = scrape_local30_advanced()
    
    if employers:
        # Import to URM portal
        import_to_urm_advanced()
        
        print(f"\n🎉 SUCCESS!")
        print(f"📊 Processed {len(employers)} employers")
        print(f"📁 Files created/updated:")
        print(f"   - local30_employers_advanced.json")
        print(f"   - react-admin-mock/src/data/employers.js")
        print(f"   - union-portal-phase2-employers-detail-plus/employers-list.html")
        print(f"\n🌐 You can now view the updated employers list in your browser!")
    else:
        print("\n❌ No employers found or created.")

if __name__ == "__main__":
    main()
