#!/usr/bin/env python3
"""
Import employer data from Excel file into URM portal
"""

import pandas as pd
import json
import re
from datetime import datetime

def import_from_excel(excel_file_path):
    print("🚀 Excel to URM Portal Importer")
    print("=" * 50)
    
    try:
        # Read Excel file
        print(f"📊 Reading Excel file: {excel_file_path}")
        
        # Try different sheet names and formats
        try:
            df = pd.read_excel(excel_file_path)
        except:
            # Try reading as CSV if Excel fails
            df = pd.read_csv(excel_file_path)
        
        print(f"✅ Loaded {len(df)} rows from Excel file")
        print(f"📋 Columns found: {list(df.columns)}")
        
        # Display first few rows
        print("\n📋 Sample data:")
        print(df.head())
        
        # Convert to employer format
        employers = []
        
        for index, row in df.iterrows():
            # Map Excel columns to employer data
            # Adjust these column names based on your Excel file
            company_name = str(row.get('Company Name', row.get('Name', row.get('Employer', ''))))
            contact_person = str(row.get('Contact Person', row.get('Contact', row.get('Manager', ''))))
            phone = str(row.get('Phone', row.get('Phone Number', 'NO PHONE NUMBER')))
            email = str(row.get('Email', row.get('Email Address', 'NO EMAIL')))
            status = str(row.get('Status', row.get('Active', 'Active')))
            address = str(row.get('Address', row.get('Location', 'Toronto, ON')))
            
            # Clean up the data
            if company_name == 'nan' or company_name == '':
                continue
                
            if phone == 'nan':
                phone = 'NO PHONE NUMBER'
            if email == 'nan':
                email = 'NO EMAIL'
            if contact_person == 'nan':
                contact_person = ''
            if address == 'nan':
                address = 'Toronto, ON'
            
            # Determine if active
            is_active = status.lower() in ['active', 'yes', 'true', '1']
            
            employer = {
                'id': f"emp_{index + 1:04d}",
                'name': company_name,
                'legalName': company_name,
                'contactPerson': contact_person,
                'phone': phone,
                'email': email,
                'status': 'Active' if is_active else 'Inactive',
                'active': is_active,
                'address': address,
                'source': 'excel_import',
                'scraped_at': datetime.now().isoformat()
            }
            
            employers.append(employer)
        
        print(f"\n📊 Processed {len(employers)} employers")
        
        # Save to JSON
        with open('employers_from_excel.json', 'w', encoding='utf-8') as f:
            json.dump(employers, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved to employers_from_excel.json")
        
        # Import to URM portal
        import_to_urm_from_excel(employers)
        
        return employers
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        return []

def import_to_urm_from_excel(employers):
    """Import the Excel data to URM portal"""
    print("\n📥 Importing to URM Portal...")
    
    try:
        # Convert to URM format
        urm_employers = []
        for i, employer in enumerate(employers, 1):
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
        
        # Update the HTML file
        update_employers_list_html_excel(urm_employers, employers)
        
        print(f"\n🎉 SUCCESS!")
        print(f"📊 Imported {len(urm_employers)} employers from Excel file")
        print(f"📁 Files updated:")
        print(f"   - react-admin-mock/src/data/employers.js")
        print(f"   - union-portal-phase2-employers-detail-plus/employers-list.html")
        print(f"   - employers_from_excel.json")
        print(f"\n🌐 You can now view the updated employers list!")
        print(f"🔗 Open: union-portal-phase2-employers-detail-plus/employers-list.html")
        
        return True
        
    except Exception as e:
        print(f"❌ Error importing to URM: {e}")
        return False

def update_employers_list_html_excel(urm_employers, detailed_employers):
    """Update the employers-list.html with the Excel data"""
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
                new_employer_data += f"    address: '{detailed.get('address', 'Toronto, ON')}',\n"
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
    # You can specify the Excel file path here
    excel_file = "employers.xlsx"  # Change this to your Excel file name
    
    print(f"📋 Looking for Excel file: {excel_file}")
    print("💡 Make sure your Excel file is in the project folder")
    print("📊 Expected columns: Company Name, Contact Person, Phone, Email, Status, Address")
    print("=" * 60)
    
    employers = import_from_excel(excel_file)
    
    if not employers:
        print(f"\n❌ No employers imported.")
        print("📋 Make sure:")
        print("   1. The Excel file is named 'employers.xlsx' and is in the project folder")
        print("   2. The file has columns like 'Company Name', 'Contact Person', etc.")
        print("   3. The file is not corrupted")

if __name__ == "__main__":
    main()
