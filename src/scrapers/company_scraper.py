#!/usr/bin/env python3
"""
Company Website Scraper for ColdReach
====================================

Scrapes company websites for mission statements, about pages,
and partnership opportunities. Focuses on extracting business
information for partnership outreach.
"""

import time
import random
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import re
from typing import List, Optional, Dict
from urllib.parse import urljoin, urlparse

# Import base scraper and lead model
from base_scraper import BaseColdReachScraper, BusinessLead

class CompanyWebsiteScraper(BaseColdReachScraper):
    """Scrape company websites for partnership information"""
    
    def __init__(self):
        super().__init__("Company Website")
        self.driver = None
        
    def setup_simple_driver(self):
        """Setup Chrome driver for website scraping"""
        try:
            options = Options()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            # Try regular webdriver first
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                from selenium.webdriver.chrome.service import Service
                
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
                self.logger.info("✅ Chrome driver setup successful")
                
            except Exception:
                self.logger.error("❌ Chrome driver setup failed")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Driver setup failed: {e}")
            return False
    
    def scrape_companies(self, target_criteria: dict, max_companies: int = 25) -> bool:
        """
        Scrape companies from a provided list of websites
        
        Args:
            target_criteria: Dict containing 'websites' list and other filters
            max_companies: Maximum number of companies to process
            
        Returns:
            bool: True if scraping was successful
        """
        websites = target_criteria.get('websites', [])
        if not websites:
            self.logger.error("❌ No websites provided in target_criteria")
            return False
        
        if not self.setup_simple_driver():
            return False
        
        try:
            companies_processed = 0
            
            for website in websites[:max_companies]:
                try:
                    self.logger.info(f"🔍 Scraping website: {website}")
                    
                    company_data = self.scrape_single_website(website)
                    if company_data:
                        self.leads.append(company_data)
                        companies_processed += 1
                        self.logger.info(f"   ✅ {company_data.company} - {company_data.partnership_potential} potential")
                    
                    # Random delay between requests
                    time.sleep(random.uniform(3, 7))
                    
                except Exception as e:
                    self.logger.warning(f"⚠️ Failed to scrape {website}: {e}")
                    continue
            
            self.logger.info(f"✅ Processed {companies_processed} company websites")
            return companies_processed > 0
            
        except Exception as e:
            self.logger.error(f"❌ Company scraping failed: {e}")
            return False
        
        finally:
            if self.driver:
                self.driver.quit()
    
    def scrape_single_website(self, website: str) -> Optional[BusinessLead]:
        """Scrape a single company website for partnership information"""
        try:
            # Ensure URL has protocol
            if not website.startswith(('http://', 'https://')):
                website = f"https://{website}"
            
            # Navigate to website
            self.driver.get(website)
            time.sleep(random.uniform(2, 4))
            
            # Extract basic company info
            company_name = self.extract_company_name(website)
            mission_statement = self.extract_mission_statement()
            description = self.extract_company_description()
            industry = self.detect_industry(mission_statement + " " + description)
            
            # Create business lead
            lead = BusinessLead(
                company=company_name,
                website=website,
                mission_statement=mission_statement,
                description=description,
                industry=industry,
                source=self.source_name
            )
            
            # Score partnership potential
            lead.partnership_potential = self.score_partnership_potential(lead)
            
            return lead
            
        except Exception as e:
            self.logger.warning(f"⚠️ Error scraping {website}: {e}")
            return None
    
    def extract_company_name(self, website: str) -> str:
        """Extract company name from website"""
        try:
            # Try to get from page title first
            title = self.driver.title
            if title and len(title) > 0:
                # Clean up common title patterns
                company_name = title.split('|')[0].split('-')[0].strip()
                if len(company_name) > 3:
                    return company_name
            
            # Fallback to domain name
            domain = urlparse(website).netloc
            domain_name = domain.replace('www.', '').split('.')[0]
            return domain_name.title()
            
        except:
            return "Unknown Company"
    
    def extract_mission_statement(self) -> str:
        """Extract mission statement from various page sections"""
        mission_selectors = [
            # Common mission statement selectors
            '[class*="mission"]',
            '[class*="about"]',
            '[id*="mission"]',
            '[id*="about"]',
            'h1, h2, h3',
            '.hero-text',
            '.intro-text',
            '[class*="vision"]',
            '[class*="purpose"]'
        ]
        
        mission_keywords = ['mission', 'vision', 'purpose', 'we believe', 'our goal', 'dedicated to', 'committed to']
        
        try:
            # Try to find mission statement
            for selector in mission_selectors:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                
                for element in elements:
                    text = element.text.strip()
                    text_lower = text.lower()
                    
                    # Check if text contains mission-like content
                    if any(keyword in text_lower for keyword in mission_keywords):
                        if 50 <= len(text) <= 500:  # Reasonable mission statement length
                            return text
            
            # Fallback: get first substantial paragraph
            paragraphs = self.driver.find_elements(By.CSS_SELECTOR, 'p')
            for p in paragraphs:
                text = p.text.strip()
                if 100 <= len(text) <= 400:  # Good paragraph length
                    return text
                    
            return ""
            
        except Exception as e:
            self.logger.warning(f"⚠️ Mission extraction failed: {e}")
            return ""
    
    def extract_company_description(self) -> str:
        """Extract general company description"""
        try:
            # Look for about page content
            about_selectors = [
                '[class*="about"]',
                '[id*="about"]',
                '.company-description',
                '.overview',
                'main p',
                '.content p'
            ]
            
            for selector in about_selectors:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                
                for element in elements:
                    text = element.text.strip()
                    if 50 <= len(text) <= 300:  # Good description length
                        return text
            
            # Fallback to meta description
            try:
                meta_desc = self.driver.find_element(By.CSS_SELECTOR, 'meta[name="description"]')
                description = meta_desc.get_attribute('content')
                if description and len(description) > 20:
                    return description
            except:
                pass
                
            return "Business services company"
            
        except Exception as e:
            self.logger.warning(f"⚠️ Description extraction failed: {e}")
            return "Professional services company"
    
    def detect_industry(self, text: str) -> str:
        """Detect industry from website content"""
        text_lower = text.lower()
        
        industry_keywords = {
            'Technology': ['software', 'tech', 'digital', 'app', 'platform', 'saas', 'cloud', 'ai', 'data'],
            'Consulting': ['consulting', 'advisory', 'strategy', 'expertise', 'solutions', 'guidance'],
            'Marketing': ['marketing', 'advertising', 'brand', 'creative', 'campaigns', 'digital marketing'],
            'Healthcare': ['health', 'medical', 'patient', 'clinical', 'healthcare', 'wellness'],
            'Finance': ['financial', 'investment', 'banking', 'insurance', 'accounting', 'wealth'],
            'Real Estate': ['real estate', 'property', 'commercial', 'residential', 'development'],
            'Manufacturing': ['manufacturing', 'production', 'industrial', 'factory', 'supply chain'],
            'Education': ['education', 'learning', 'training', 'academic', 'school', 'university']
        }
        
        # Score each industry
        industry_scores = {}
        for industry, keywords in industry_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                industry_scores[industry] = score
        
        # Return highest scoring industry
        if industry_scores:
            return max(industry_scores, key=industry_scores.get)
        
        return 'Business Services'

# Test function
def test_company_scraper():
    """Test the company website scraper"""
    print("🎯 Testing Company Website scraper...")
    
    scraper = CompanyWebsiteScraper()
    
    # Test with sample websites
    test_criteria = {
        'websites': [
            'https://example-consulting.com',
            'https://techstartup.com',
            'https://creativestudio.com'
        ]
    }
    
    if scraper.scrape_companies(test_criteria, max_companies=3):
        csv_file = scraper.save_to_csv()
        
        print(f"✅ SUCCESS! Found {scraper.get_leads_count()} partnership prospects")
        print(f"📄 Saved to: {csv_file}")
        
        # Show sample
        for i, lead in enumerate(scraper.leads[:3]):
            print(f"   {i+1}. {lead.company} - {lead.partnership_potential} potential")
        
        return csv_file
    else:
        print("❌ Company scraper failed")
        return None

if __name__ == "__main__":
    test_company_scraper()
