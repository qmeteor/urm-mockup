#!/usr/bin/env python3
"""
Debug the Local 30 scraper to see what's happening
"""

import requests
from bs4 import BeautifulSoup
import json

def debug_scraper():
    print("🔍 Debugging Local 30 Portal Access")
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
        print(f"🌐 Trying to access: {url}")
        response = session.get(url, timeout=15)
        
        print(f"📊 Status Code: {response.status_code}")
        print(f"📏 Content Length: {len(response.content)}")
        print(f"🔗 Final URL: {response.url}")
        
        # Check response headers
        print("\n📋 Response Headers:")
        for key, value in response.headers.items():
            if key.lower() in ['content-type', 'location', 'set-cookie']:
                print(f"   {key}: {value}")
        
        # Check if we got redirected
        if response.url != url:
            print(f"🔄 Redirected to: {response.url}")
        
        # Try to parse the content
        try:
            soup = BeautifulSoup(response.content, 'html.parser')
            title = soup.find('title')
            if title:
                print(f"📄 Page Title: {title.get_text()}")
            
            # Look for specific content
            page_text = soup.get_text().lower()
            
            keywords = ['employer', 'company', 'business', 'login', 'password', 'sign in', 'employment']
            found_keywords = []
            for keyword in keywords:
                if keyword in page_text:
                    found_keywords.append(keyword)
            
            print(f"🔍 Keywords found: {', '.join(found_keywords)}")
            
            # Look for forms
            forms = soup.find_all('form')
            print(f"📝 Forms found: {len(forms)}")
            
            # Look for tables
            tables = soup.find_all('table')
            print(f"📊 Tables found: {len(tables)}")
            
            # Look for links
            links = soup.find_all('a', href=True)
            employer_links = [link for link in links if 'employer' in link.get('href', '').lower()]
            print(f"🔗 Employer links found: {len(employer_links)}")
            
            # Save a sample of the content for inspection
            with open('debug_page_content.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("💾 Saved page content to debug_page_content.html")
            
        except Exception as e:
            print(f"❌ Error parsing content: {e}")
        
    except Exception as e:
        print(f"❌ Error accessing URL: {e}")

if __name__ == "__main__":
    debug_scraper()
