// Browser Console Script to Extract All Employers from Local 30 Portal
// Run this in your browser's Developer Console (F12) while on the Local 30 portal page

console.log("🚀 Starting Local 30 Employer Extraction...");

// Function to extract all employers from the page
function extractAllEmployers() {
    const employers = [];
    
    // Try different selectors to find employer elements
    const selectors = [
        'div[class*="employer"]',
        'div[class*="company"]',
        'ul li',
        'div[role="listbox"] li',
        'div[role="list"] li',
        'div[class*="list"] li',
        'div[class*="item"]',
        'a[href*="employer"]',
        'div[onclick*="employer"]'
    ];
    
    let foundElements = [];
    
    // Try each selector
    for (const selector of selectors) {
        const elements = document.querySelectorAll(selector);
        if (elements.length > 5) { // More than just headers
            console.log(`✅ Found ${elements.length} elements with selector: ${selector}`);
            foundElements = Array.from(elements);
            break;
        }
    }
    
    // If no structured elements found, look for text patterns
    if (foundElements.length === 0) {
        console.log("🔍 No structured elements found, searching page text...");
        const pageText = document.body.innerText;
        
        // Look for employer patterns
        const patterns = [
            /([A-Z][A-Z0-9\s&\.]+(?:ONTARIO|INC|LTD|CORP|COMPANY|CO\.?)(?:\s*\([^)]+\))?)/g,
            /([A-Z][A-Z0-9\s&\.]+(?:INC|LTD|CORP|COMPANY|CO\.?)(?:\s*\([^)]+\))?)/g
        ];
        
        for (const pattern of patterns) {
            const matches = pageText.match(pattern);
            if (matches) {
                foundElements = matches.map(text => ({ innerText: text }));
                console.log(`✅ Found ${matches.length} employer patterns in text`);
                break;
            }
        }
    }
    
    // Process found elements
    for (const element of foundElements) {
        const text = element.innerText || element;
        
        if (text && 
            text.length > 5 && 
            text.length < 100 &&
            (text.includes('ONTARIO') || text.includes('INC') || text.includes('LTD') || text.includes('CORP')) &&
            !['filter employers...', 'employers', 'add', 'search'].includes(text.toLowerCase())) {
            
            // Extract company name and contact person
            const nameMatch = text.match(/^([^(]+)(?:\s*\(([^)]+)\))?/);
            if (nameMatch) {
                const companyName = nameMatch[1].trim();
                const contactPerson = nameMatch[2] ? nameMatch[2].trim() : '';
                const isDormant = text.includes('DORMANT');
                
                const employer = {
                    id: `emp_${employers.length + 1}`,
                    name: companyName,
                    legalName: companyName,
                    contactPerson: contactPerson,
                    phone: 'NO PHONE NUMBER',
                    email: 'NO EMAIL',
                    status: isDormant ? 'Inactive' : 'Active',
                    active: !isDormant,
                    source: 'local30_browser_extraction',
                    scrapedAt: new Date().toISOString(),
                    originalText: text
                };
                
                // Avoid duplicates
                if (!employers.find(emp => emp.name === employer.name)) {
                    employers.push(employer);
                }
            }
        }
    }
    
    return employers;
}

// Extract employers
const employers = extractAllEmployers();

console.log(`📊 Found ${employers.length} employers:`);
employers.slice(0, 10).forEach((emp, i) => {
    console.log(`${i + 1}. ${emp.name} (${emp.contactPerson}) - ${emp.status}`);
});

if (employers.length > 10) {
    console.log(`... and ${employers.length - 10} more`);
}

// Create downloadable JSON file
const dataStr = JSON.stringify(employers, null, 2);
const dataBlob = new Blob([dataStr], {type: 'application/json'});
const url = URL.createObjectURL(dataBlob);

// Create download link
const link = document.createElement('a');
link.href = url;
link.download = 'local30_employers.json';
link.textContent = 'Download Employers Data';
link.style.cssText = 'position: fixed; top: 10px; right: 10px; z-index: 9999; background: #007bff; color: white; padding: 10px; border-radius: 5px; text-decoration: none;';

document.body.appendChild(link);

console.log("✅ Download link created! Click the blue button in the top-right corner to download the data.");
console.log("📁 The file will be named 'local30_employers.json'");

// Also copy to clipboard
navigator.clipboard.writeText(dataStr).then(() => {
    console.log("📋 Data also copied to clipboard!");
}).catch(() => {
    console.log("⚠️ Could not copy to clipboard, but download link is available.");
});

// Return the data for manual copying if needed
window.extractedEmployers = employers;
console.log("💡 Data is also available as window.extractedEmployers for manual access");
