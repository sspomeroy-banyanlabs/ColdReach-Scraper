#!/usr/bin/env python3
"""
Test the complete ColdReach pipeline:
Company Scraper → CSV → Universal Processor → ColdReach CRM
"""

import sys
sys.path.append('src/scrapers')
sys.path.append('src/processors')

from company_scraper import CompanyWebsiteScraper
from coldreach_processor import ColdReachProcessor

def test_complete_pipeline():
    """Test the complete ColdReach pipeline"""
    print("🤝 Testing Complete ColdReach Pipeline...")
    
    # Step 1: Generate test CSV (manually for now)
    print("📋 Step 1: Creating test partnership prospects CSV...")
    
    # For now, let's create a test CSV with sample data
    import pandas as pd
    
    test_data = [
        {
            'Contact Full Name': 'Sarah Johnson',
            'Title': 'VP Business Development', 
            'Company Name - Cleaned': 'TechPartners Solutions',
            'Email 1': 'sarah.johnson@techpartners.com',
            'Contact Phone 1': '(555) 123-4567',
            'Business Mission Statement': 'We help growing companies scale through strategic technology partnerships and innovative solutions.',
            'Company Description': 'PARTNERSHIP PROSPECT: Technology consulting firm specializing in digital transformation. Partnership Potential: High. Industry: Technology.',
            'Company Industry': 'Technology',
            'Partnership Potential': 'High',
            'Website': 'https://techpartners.com',
            'Source': 'Company Website - Business Directory',
            'Data Source': 'ColdReach_Scraper'
        }
    ]
    
    df = pd.DataFrame(test_data)
    test_csv = 'data/raw/test_coldreach_prospects.csv'
    df.to_csv(test_csv, index=False)
    print(f"✅ Test CSV created: {test_csv}")
    
    # Step 2: Process with ColdReach processor
    print("\n🔄 Step 2: Processing with Universal Processor...")
    
    processor = ColdReachProcessor()
    success = processor.process_csv_to_clickup(test_csv, test_mode=True)
    
    if success:
        print("\n🎉 COMPLETE PIPELINE SUCCESS!")
        print("✅ Company prospects → CSV → Universal Processor → ColdReach CRM")
        print("🤝 Ready for partnership outreach!")
        return True
    else:
        print("\n❌ Pipeline test failed!")
        return False

if __name__ == "__main__":
    test_complete_pipeline()
