#!/usr/bin/env python3
"""
Import scraped Local 30 employer data into URM Portal
"""

import json
import os
import re
from datetime import datetime

class URMDataImporter:
    def __init__(self):
        self.employers_data = []
        self.urm_employers_path = "react-admin-mock/src/data/employers.js"
        
    def load_scraped_data(self, json_file='local30_all_employers.json'):
        """Load scraped employer data from JSON file"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                self.employers_data = json.load(f)
            print(f"✅ Loaded {len(self.employers_data)} employers from {json_file}")
            return True
        except FileNotFoundError:
            print(f"❌ File {json_file} not found. Please run the scraper first.")
            return False
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return False
    
    def convert_to_urm_format(self):
        """Convert scraped data to URM portal format"""
        urm_employers = []
        
        for i, employer in enumerate(self.employers_data, 1):
            # Generate a simple ID if not present
            emp_id = employer.get('id', f"emp_{i:04d}")
            if emp_id.startswith('emp_'):
                emp_id = i + 100  # Start from 101 to avoid conflicts
            
            # Extract city and state from address if available
            city = "Unknown"
            state = "Unknown"
            if employer.get('address'):
                address_parts = employer['address'].split(',')
                if len(address_parts) >= 2:
                    city = address_parts[-2].strip()
                    state = address_parts[-1].strip()
            elif 'Toronto' in employer.get('name', ''):
                city = "Toronto"
                state = "ON"
            elif 'Mississauga' in employer.get('name', ''):
                city = "Mississauga"
                state = "ON"
            
            # Create URM format employer
            urm_employer = {
                'id': emp_id,
                'name': employer.get('name', 'Unknown Company'),
                'status': 'Active' if employer.get('active', True) else 'Inactive',
                'ein': self.generate_ein(employer.get('name', '')),
                'phone': employer.get('phone', '555-0000'),
                'email': employer.get('email', 'info@company.com'),
                'city': city,
                'state': state,
                'legalName': employer.get('legalName', employer.get('name', 'Unknown Company')),
                'address': employer.get('address', ''),
                'website': employer.get('website', 'no website...'),
                'contactPerson': employer.get('contactPerson', ''),
                'contactPhone': employer.get('phone', 'NO PHONE NUMBER'),
                'contactEmail': employer.get('email', 'NO EMAIL'),
                'active': employer.get('active', True),
                'source': 'local30_scraped',
                'scrapedAt': employer.get('scraped_at', datetime.now().isoformat())
            }
            
            urm_employers.append(urm_employer)
        
        return urm_employers
    
    def generate_ein(self, company_name):
        """Generate a simple EIN-like identifier"""
        # Simple hash-based EIN generation
        hash_val = abs(hash(company_name)) % 100000000
        return f"{hash_val:02d}-{hash_val % 1000000:07d}"
    
    def update_employers_js_file(self, urm_employers):
        """Update the employers.js file with new data"""
        try:
            # Create the JavaScript content
            js_content = "export const employers = [\n"
            
            for employer in urm_employers:
                js_content += f"  {{ id: {employer['id']}, name: '{employer['name']}', status: '{employer['status']}', ein: '{employer['ein']}', phone: '{employer['phone']}', email: '{employer['email']}', city: '{employer['city']}', state: '{employer['state']}' }},\n"
            
            js_content += "]\n\n"
            
            # Write to file
            with open(self.urm_employers_path, 'w', encoding='utf-8') as f:
                f.write(js_content)
            
            print(f"✅ Updated {self.urm_employers_path} with {len(urm_employers)} employers")
            return True
            
        except Exception as e:
            print(f"❌ Error updating employers.js: {e}")
            return False
    
    def create_employer_detail_pages(self, urm_employers):
        """Create individual employer detail pages"""
        try:
            # Read the template
            template_path = "union-portal-phase2-employers-detail-plus/employer-detail.html"
            
            if not os.path.exists(template_path):
                print(f"❌ Template file {template_path} not found")
                return False
            
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Create a directory for individual employer pages
            employer_pages_dir = "union-portal-phase2-employers-detail-plus/employers"
            os.makedirs(employer_pages_dir, exist_ok=True)
            
            created_pages = 0
            for employer in urm_employers[:10]:  # Limit to first 10 for now
                # Create filename from employer name
                safe_name = re.sub(r'[^a-zA-Z0-9\s-]', '', employer['name'])
                safe_name = re.sub(r'\s+', '-', safe_name.lower())
                filename = f"{safe_name}-{employer['id']}.html"
                
                # Replace template variables
                page_content = template_content.replace(
                    'const employerId = urlParams.get(\'id\');',
                    f'const employerId = \'{employer["id"]}\';'
                )
                
                # Write individual page
                page_path = os.path.join(employer_pages_dir, filename)
                with open(page_path, 'w', encoding='utf-8') as f:
                    f.write(page_content)
                
                created_pages += 1
            
            print(f"✅ Created {created_pages} individual employer pages in {employer_pages_dir}")
            return True
            
        except Exception as e:
            print(f"❌ Error creating employer pages: {e}")
            return False
    
    def update_employers_list_html(self, urm_employers):
        """Update the employers-list.html with scraped data"""
        try:
            list_path = "union-portal-phase2-employers-detail-plus/employers-list.html"
            
            if not os.path.exists(list_path):
                print(f"❌ Employers list file {list_path} not found")
                return False
            
            with open(list_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Find the JavaScript section and update the employer data
            # Look for the employerData object
            pattern = r'(const employerData = \{[\s\S]*?\});'
            match = re.search(pattern, html_content)
            
            if match:
                # Create new employer data
                new_employer_data = "const employerData = {\n"
                for employer in urm_employers[:50]:  # Limit to first 50 for performance
                    safe_id = employer['name'].lower().replace(' ', '-').replace('&', 'and')
                    new_employer_data += f"  '{safe_id}': {{\n"
                    new_employer_data += f"    id: '{employer['id']}',\n"
                    new_employer_data += f"    name: '{employer['name']}',\n"
                    new_employer_data += f"    legalName: '{employer['legalName']}',\n"
                    new_employer_data += f"    workPhone: '{employer['phone']}',\n"
                    new_employer_data += f"    faxPhone: '',\n"
                    new_employer_data += f"    website: '{employer['website']}',\n"
                    new_employer_data += f"    contactPerson: '{employer['contactPerson']}',\n"
                    new_employer_data += f"    contactPhone: '{employer['contactPhone']}',\n"
                    new_employer_data += f"    contactEmail: '{employer['contactEmail']}',\n"
                    new_employer_data += f"    address: '{employer['address']}',\n"
                    new_employer_data += f"    active: {str(employer['active']).lower()}\n"
                    new_employer_data += f"  }},\n"
                
                new_employer_data += "};"
                
                # Replace the old data
                updated_content = re.sub(pattern, new_employer_data, html_content)
                
                # Write updated file
                with open(list_path, 'w', encoding='utf-8') as f:
                    f.write(updated_content)
                
                print(f"✅ Updated {list_path} with {len(urm_employers)} employers")
                return True
            else:
                print("❌ Could not find employerData object in HTML file")
                return False
                
        except Exception as e:
            print(f"❌ Error updating employers list HTML: {e}")
            return False
    
    def run_import(self):
        """Run the complete import process"""
        print("🚀 URM Portal Data Import")
        print("=" * 40)
        
        # Step 1: Load scraped data
        if not self.load_scraped_data():
            return False
        
        # Step 2: Convert to URM format
        print("\n🔄 Converting data to URM format...")
        urm_employers = self.convert_to_urm_format()
        print(f"✅ Converted {len(urm_employers)} employers")
        
        # Step 3: Update employers.js file
        print("\n📝 Updating employers.js file...")
        self.update_employers_js_file(urm_employers)
        
        # Step 4: Update employers-list.html
        print("\n🌐 Updating employers-list.html...")
        self.update_employers_list_html(urm_employers)
        
        # Step 5: Create individual pages (optional)
        print("\n📄 Creating individual employer pages...")
        self.create_employer_detail_pages(urm_employers)
        
        print(f"\n✅ Import Complete!")
        print(f"📊 Imported {len(urm_employers)} employers into URM Portal")
        print(f"📁 Files updated:")
        print(f"   - {self.urm_employers_path}")
        print(f"   - union-portal-phase2-employers-detail-plus/employers-list.html")
        print(f"   - Individual employer pages created")
        
        return True

def main():
    importer = URMDataImporter()
    importer.run_import()

if __name__ == "__main__":
    main()
