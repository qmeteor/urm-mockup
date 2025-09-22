// Comprehensive Browser Console Script to Extract ALL Employers from Local 30 Portal
// Run this in your browser's Developer Console (F12) while on the Local 30 portal page

console.log("🚀 Comprehensive Local 30 Employer Extraction...");
console.log("📋 This script will try multiple methods to find all employers");

// Function to extract all employers from the page
function extractAllEmployers() {
    const employers = [];
    const seenNames = new Set();
    
    console.log("🔍 Method 1: Looking for structured elements...");
    
    // Method 1: Try different selectors to find employer elements
    const selectors = [
        'div[class*="employer"]',
        'div[class*="company"]',
        'ul li',
        'div[role="listbox"] li',
        'div[role="list"] li',
        'div[class*="list"] li',
        'div[class*="item"]',
        'a[href*="employer"]',
        'div[onclick*="employer"]',
        'tr td',
        'tbody tr',
        'div[data-employer]',
        'div[data-company]',
        'span[class*="employer"]',
        'span[class*="company"]'
    ];
    
    let foundElements = [];
    
    for (const selector of selectors) {
        try {
            const elements = document.querySelectorAll(selector);
            if (elements.length > 5) { // More than just headers
                console.log(`✅ Found ${elements.length} elements with selector: ${selector}`);
                foundElements = Array.from(elements);
                break;
            }
        } catch (e) {
            console.log(`⚠️ Error with selector ${selector}: ${e.message}`);
        }
    }
    
    // Method 2: If no structured elements found, look for text patterns
    if (foundElements.length === 0) {
        console.log("🔍 Method 2: No structured elements found, searching page text...");
        const pageText = document.body.innerText;
        
        // Look for employer patterns in the text
        const patterns = [
            /([A-Z][A-Z0-9\s&\.]+(?:ONTARIO|INC|LTD|CORP|COMPANY|CO\.?)(?:\s*\([^)]+\))?)/g,
            /([A-Z][A-Z0-9\s&\.]+(?:INC|LTD|CORP|COMPANY|CO\.?)(?:\s*\([^)]+\))?)/g,
            /([A-Z][A-Z0-9\s&\.]+(?:CONSTRUCTION|ROOFING|ELECTRIC|PLUMBING|HVAC|SHEET|METAL)(?:\s*\([^)]+\))?)/g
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
    
    // Method 3: Look for any text that looks like company names
    if (foundElements.length === 0) {
        console.log("🔍 Method 3: Looking for any company-like text...");
        const allText = document.body.innerText;
        const lines = allText.split('\n');
        
        for (const line of lines) {
            const trimmedLine = line.trim();
            if (trimmedLine.length > 5 && 
                trimmedLine.length < 100 &&
                (trimmedLine.includes('ONTARIO') || 
                 trimmedLine.includes('INC') || 
                 trimmedLine.includes('LTD') || 
                 trimmedLine.includes('CORP') ||
                 trimmedLine.includes('CONSTRUCTION') ||
                 trimmedLine.includes('ROOFING') ||
                 trimmedLine.includes('ELECTRIC') ||
                 trimmedLine.includes('PLUMBING')) &&
                !['filter employers...', 'employers', 'add', 'search', 'ontario'].includes(trimmedLine.toLowerCase())) {
                
                foundElements.push({ innerText: trimmedLine });
            }
        }
        
        if (foundElements.length > 0) {
            console.log(`✅ Found ${foundElements.length} company-like text entries`);
        }
    }
    
    // Method 4: Look in all divs, spans, and other elements
    if (foundElements.length === 0) {
        console.log("🔍 Method 4: Searching all elements...");
        const allElements = document.querySelectorAll('div, span, p, td, li, a, h1, h2, h3, h4, h5, h6');
        
        for (const element of allElements) {
            const text = element.innerText || element.textContent || '';
            const trimmedText = text.trim();
            
            if (trimmedText.length > 5 && 
                trimmedText.length < 100 &&
                (trimmedText.includes('ONTARIO') || 
                 trimmedText.includes('INC') || 
                 trimmedText.includes('LTD') || 
                 trimmedText.includes('CORP')) &&
                !['filter employers...', 'employers', 'add', 'search'].includes(trimmedText.toLowerCase())) {
                
                foundElements.push({ innerText: trimmedText });
            }
        }
        
        if (foundElements.length > 0) {
            console.log(`✅ Found ${foundElements.length} elements with company text`);
        }
    }
    
    // Process found elements
    console.log(`📊 Processing ${foundElements.length} found elements...`);
    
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
                
                // Avoid duplicates
                if (!seenNames.has(companyName)) {
                    seenNames.add(companyName);
                    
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

if (employers.length === 0) {
    console.log("❌ No employers found. Let's debug...");
    console.log("🔍 Page title:", document.title);
    console.log("🔍 Page URL:", window.location.href);
    console.log("🔍 Body text length:", document.body.innerText.length);
    console.log("🔍 First 500 characters of page text:");
    console.log(document.body.innerText.substring(0, 500));
} else {
    // Create downloadable JSON file
    const dataStr = JSON.stringify(employers, null, 2);
    const dataBlob = new Blob([dataStr], {type: 'application/json'});
    const url = URL.createObjectURL(dataBlob);

    // Create download link
    const link = document.createElement('a');
    link.href = url;
    link.download = 'local30_employers.json';
    link.textContent = `Download ${employers.length} Employers`;
    link.style.cssText = 'position: fixed; top: 10px; right: 10px; z-index: 9999; background: #007bff; color: white; padding: 10px; border-radius: 5px; text-decoration: none; font-weight: bold;';

    document.body.appendChild(link);

    console.log("✅ Download link created! Click the blue button in the top-right corner to download the data.");
    console.log("📁 The file will be named 'local30_employers.json'");

    // Also copy to clipboard
    navigator.clipboard.writeText(dataStr).then(() => {
        console.log("📋 Data also copied to clipboard!");
    }).catch(() => {
        console.log("⚠️ Could not copy to clipboard, but download link is available.");
    });

    // Return the data for manual access
    window.extractedEmployers = employers;
    console.log("💡 Data is also available as window.extractedEmployers for manual access");
}
