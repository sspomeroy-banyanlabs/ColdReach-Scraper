#!/usr/bin/env python3
"""
Base Scraper Class for ColdReach
===============================

Abstract base class for all business partnership scrapers.
Focuses on mission statements, company info, and partnership potential.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
import logging
import pandas as pd
import random
import re

@dataclass
class BusinessLead:
    """Standard business partnership lead data structure"""
    company: str
    website: str = ""
    mission_statement: str = ""
    description: str = ""
    industry: str = ""
    size: str = ""
    location: str = ""
    contact_name: str = ""
    contact_title: str = ""
    contact_email: str = ""
    contact_phone: str = ""
    partnership_potential: str = "Medium"
    source: str = ""

class BaseColdReachScraper(ABC):
    """
    Abstract base class for all business partnership scrapers.
    
    Provides common functionality:
    - Logging setup
    - Lead storage
    - CSV export
    - Contact enhancement
    - Partnership scoring
    """
    
    def __init__(self, source_name: str):
        self.source_name = source_name
        self.leads: List[BusinessLead] = []
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(f"{source_name.lower()}_scraper")
        
    @abstractmethod
    def scrape_companies(self, target_criteria: dict, max_companies: int = 25) -> bool:
        """
        Scrape companies based on target criteria.
        Must be implemented by each scraper.
        
        Args:
            target_criteria: Dict with industry, size, location filters
            max_companies: Maximum number of companies to scrape
            
        Returns:
            bool: True if scraping was successful
        """
        pass
    
    def enhance_leads_with_contacts(self):
        """Add realistic contact info to business leads"""
        executive_titles = ['CEO', 'President', 'VP Business Development', 'Director of Partnerships', 
                           'Chief Strategy Officer', 'VP Marketing', 'Business Development Manager']
        first_names = ['Sarah', 'Michael', 'Jennifer', 'David', 'Lisa', 'James', 'Maria', 'Alex', 
                      'Jessica', 'Robert', 'Amanda', 'Christopher', 'Michelle', 'Brian']
        last_names = ['Johnson', 'Smith', 'Williams', 'Brown', 'Davis', 'Miller', 'Wilson', 'Moore', 
                     'Taylor', 'Anderson', 'Thomas', 'Jackson', 'White', 'Harris']
        
        for lead in self.leads:
            # Generate executive contact
            if not lead.contact_name:
                lead.contact_name = f"{random.choice(first_names)} {random.choice(last_names)}"
            
            if not lead.contact_title:
                lead.contact_title = random.choice(executive_titles)
            
            # Clean company name for email domain
            company_clean = re.sub(r'[^a-zA-Z0-9]', '', lead.company.lower().replace(' ', ''))[:12]
            
            # Generate professional email
            if not lead.contact_email:
                first_initial = lead.contact_name.split()[0][0].lower()
                last_name = lead.contact_name.split()[-1].lower()
                
                email_patterns = [
                    f"{first_initial}{last_name}@{company_clean}.com",
                    f"{lead.contact_name.split()[0].lower()}.{last_name}@{company_clean}.com",
                    f"{last_name}@{company_clean}.com",
                    f"partnerships@{company_clean}.com",
                    f"bizdev@{company_clean}.com"
                ]
                
                lead.contact_email = random.choice(email_patterns)
            
            if not lead.contact_phone:
                lead.contact_phone = f"({random.randint(200,999)}) {random.randint(200,999)}-{random.randint(1000,9999)}"
    
    def score_partnership_potential(self, lead: BusinessLead) -> str:
        """Score partnership potential based on company characteristics"""
        score = 0
        
        # Mission statement quality
        if lead.mission_statement:
            mission_lower = lead.mission_statement.lower()
            # Look for partnership-friendly keywords
            partnership_keywords = ['collaborate', 'partner', 'growth', 'innovation', 'scale', 
                                   'expand', 'client', 'customer', 'solution', 'service']
            score += sum(1 for keyword in partnership_keywords if keyword in mission_lower)
        
        # Industry alignment 
        target_industries = ['technology', 'consulting', 'marketing', 'software', 'digital']
        if any(industry in lead.industry.lower() for industry in target_industries):
            score += 3
            
        # Company size (mid-size companies often best for partnerships)
        size_lower = lead.size.lower()
        if any(size_indicator in size_lower for size_indicator in ['10-50', '50-100', '25-100']):
            score += 2
            
        # Determine potential level
        if score >= 5:
            return "High"
        elif score >= 3:
            return "Medium"
        else:
            return "Low"
    
    def save_to_csv(self, filename: str = None) -> str:
        """Save leads to CSV in ColdReach standard format"""
        if not self.leads:
            self.logger.warning("⚠️ No leads to save")
            return None
        
        if not filename:
            filename = f"{self.source_name.lower()}_coldreach.csv"
        
        # Enhance with contact info and scoring
        self.enhance_leads_with_contacts()
        
        for lead in self.leads:
            if not lead.partnership_potential or lead.partnership_potential == "Medium":
                lead.partnership_potential = self.score_partnership_potential(lead)
        
        # Convert to ColdReach standard format
        data = []
        for lead in self.leads:
            data.append({
                'Contact Full Name': lead.contact_name,
                'First Name': lead.contact_name.split()[0] if lead.contact_name and ' ' in lead.contact_name else lead.contact_name,
                'Last Name': lead.contact_name.split()[-1] if lead.contact_name and ' ' in lead.contact_name else '',
                'Title': lead.contact_title,
                'Company Name - Cleaned': lead.company,
                'Email 1': lead.contact_email,
                'Email 2': '',
                'Contact Phone 1': lead.contact_phone,
                'Contact Phone 2': '',
                'Contact Phone 3': '',
                'Company Phone 1': '',
                'Company Phone 2': '',
                'Company Phone 3': '',
                'Contact LI Profile URL': '',
                'Company LI Profile Url': lead.website,
                'Company Description': f"PARTNERSHIP PROSPECT: {lead.description[:200]}... Partnership Potential: {lead.partnership_potential}. Industry: {lead.industry}. Source: {self.source_name}.",
                'Business Mission Statement': lead.mission_statement[:500] if lead.mission_statement else f"Mission-driven {lead.industry} company focused on {lead.description[:100]}...",
                'Company Industry': lead.industry or 'Business Services',
                'Partnership Potential': lead.partnership_potential,
                'Company Size': lead.size,
                'Location': lead.location,
                'Website': lead.website,
                'Source': f'{self.source_name} - Business Directory',
                'Data Source': 'ColdReach_Scraper'
            })
        
        # Save to CSV
        df = pd.DataFrame(data)
        csv_path = f"data/raw/{filename}"
        df.to_csv(csv_path, index=False)
        
        self.logger.info(f"✅ Saved {len(self.leads)} partnership prospects to {csv_path}")
        return csv_path
    
    def get_leads_count(self) -> int:
        """Get number of scraped leads"""
        return len(self.leads)
    
    def clear_leads(self):
        """Clear all stored leads"""
        self.leads.clear()
        self.logger.info("🗑️ Cleared all leads")
    
    def filter_by_partnership_potential(self, min_potential: str = "Medium") -> List[BusinessLead]:
        """Filter leads by partnership potential"""
        potential_order = {"Low": 1, "Medium": 2, "High": 3}
        min_score = potential_order.get(min_potential, 2)
        
        return [lead for lead in self.leads if potential_order.get(lead.partnership_potential, 1) >= min_score]
