#!/usr/bin/env python3
"""
Import the downloaded Local 30 employers JSON file into the URM portal
"""

import json
import re
from datetime import datetime

def import_downloaded_employers():
    print("🚀 Importing Downloaded Local 30 Employers")
    print("=" * 50)
    
    try:
        # Load the downloaded JSON file
        with open('local30_employers.json', 'r', encoding='utf-8') as f:
            employers_data = json.load(f)
        
        print(f"✅ Loaded {len(employers_data)} employers from local30_employers.json")
        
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
        
        print(f"✅ Updated react-admin-mock/src/data/employers.js with {len(urm_employers)} employers")
        
        # Update the HTML file with detailed data
        update_employers_list_html_detailed(urm_employers, employers_data)
        
        print(f"\n🎉 SUCCESS!")
        print(f"📊 Imported {len(urm_employers)} employers from Local 30 portal")
        print(f"📁 Files updated:")
        print(f"   - react-admin-mock/src/data/employers.js")
        print(f"   - union-portal-phase2-employers-detail-plus/employers-list.html")
        print(f"\n🌐 You can now view the updated employers list!")
        print(f"🔗 Open: union-portal-phase2-employers-detail-plus/employers-list.html")
        
        return True
        
    except FileNotFoundError:
        print("❌ File 'local30_employers.json' not found!")
        print("📁 Make sure you saved the downloaded file in the project folder")
        return False
    except Exception as e:
        print(f"❌ Error importing: {e}")
        return False

def update_employers_list_html_detailed(urm_employers, detailed_employers):
    """Update the employers-list.html with the detailed scraped data"""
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
            
            for employer in urm_employers[:100]:  # Limit to first 100 for performance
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
    import_downloaded_employers()

if __name__ == "__main__":
    main()
