"""
GitHub Selenium Browser Scraper
=================================
Uses Selenium WebDriver to automate a real browser for scraping dynamic content.
This approach can handle JavaScript-rendered content and interactive elements.

Best For:
- Pages with heavy JavaScript
- Content loaded after page load (AJAX)
- Simulating user interactions
- Taking screenshots
- Testing web scraping strategies

Note: Requires ChromeDriver or GeckoDriver installed.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import json
import time

class GitHubSeleniumScraper:
    def __init__(self, headless=True):
        """Initialize Selenium WebDriver."""
        chrome_options = Options()
        
        if headless:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        # Automatically download and manage ChromeDriver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.wait = WebDriverWait(self.driver, 10)
    
    def scrape_trending_page(self, language=None, since='daily'):
        """Scrape GitHub trending repositories page."""
        url = 'https://github.com/trending'
        if language:
            url += f'/{language}'
        url += f'?since={since}'
        
        self.driver.get(url)
        time.sleep(2)  # Wait for dynamic content
        
        trending_repos = []
        
        try:
            # Find all repository articles
            repos = self.driver.find_elements(By.CSS_SELECTOR, 'article.Box-row')
            
            for repo in repos:
                repo_data = {}
                
                # Repository name and link
                try:
                    name_element = repo.find_element(By.CSS_SELECTOR, 'h2 a')
                    repo_data['name'] = name_element.text.strip().replace('\n', '').replace(' ', '')
                    repo_data['url'] = name_element.get_attribute('href')
                except:
                    continue
                
                # Description
                try:
                    desc_element = repo.find_element(By.CSS_SELECTOR, 'p')
                    repo_data['description'] = desc_element.text.strip()
                except:
                    repo_data['description'] = ''
                
                # Language
                try:
                    lang_element = repo.find_element(By.CSS_SELECTOR, 'span[itemprop="programmingLanguage"]')
                    repo_data['language'] = lang_element.text.strip()
                except:
                    repo_data['language'] = 'Unknown'
                
                # Stars
                try:
                    star_elements = repo.find_elements(By.CSS_SELECTOR, 'svg.octicon-star')
                    if star_elements:
                        star_parent = star_elements[0].find_element(By.XPATH, '..')
                        repo_data['total_stars'] = star_parent.text.strip()
                except:
                    pass
                
                # Stars today
                try:
                    today_element = repo.find_element(By.CSS_SELECTOR, 'span.d-inline-block.float-sm-right')
                    repo_data['stars_today'] = today_element.text.strip()
                except:
                    pass
                
                trending_repos.append(repo_data)
        
        except Exception as e:
            print(f"Error scraping trending page: {e}")
        
        return trending_repos
    
    def scrape_user_overview(self, username):
        """Scrape user profile with dynamic content."""
        url = f'https://github.com/{username}'
        self.driver.get(url)
        
        # Wait for contribution graph to load
        try:
            self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, 'ContributionCalendar')))
        except:
            pass
        
        user_data = {
            'username': username,
            'url': url
        }
        
        # Get contribution count
        try:
            contrib_element = self.driver.find_element(By.CSS_SELECTOR, 'h2.f4.text-normal.mb-2')
            user_data['contributions'] = contrib_element.text.strip()
        except:
            pass
        
        # Get contribution graph data
        try:
            contrib_days = self.driver.find_elements(By.CSS_SELECTOR, 'td.ContributionCalendar-day')
            total_contributions = 0
            for day in contrib_days:
                count = day.get_attribute('data-level')
                if count and count.isdigit():
                    total_contributions += int(count)
            user_data['total_contributions'] = total_contributions
        except:
            pass
        
        # Get popular repositories
        try:
            popular_repos = []
            repo_elements = self.driver.find_elements(By.CSS_SELECTOR, 'div.pinned-item-list-item')[:6]
            
            for repo_elem in repo_elements:
                repo_name = repo_elem.find_element(By.CSS_SELECTOR, 'span.repo').text
                try:
                    description = repo_elem.find_element(By.CSS_SELECTOR, 'p.pinned-item-desc').text
                except:
                    description = ''
                
                popular_repos.append({
                    'name': repo_name,
                    'description': description
                })
            
            user_data['pinned_repos'] = popular_repos
        except:
            pass
        
        return user_data
    
    def search_repositories(self, query, max_results=10):
        """Search repositories and scrape results."""
        url = f'https://github.com/search?q={query}&type=repositories'
        self.driver.get(url)
        
        # Wait for results to load
        try:
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'ul.repo-list')))
        except:
            print("Search results did not load")
            return []
        
        time.sleep(2)
        
        results = []
        
        try:
            repo_items = self.driver.find_elements(By.CSS_SELECTOR, 'li.repo-list-item')[:max_results]
            
            for item in repo_items:
                repo_data = {}
                
                # Repository name
                try:
                    name_element = item.find_element(By.CSS_SELECTOR, 'a.v-align-middle')
                    repo_data['full_name'] = name_element.text.strip()
                    repo_data['url'] = name_element.get_attribute('href')
                except:
                    continue
                
                # Description
                try:
                    desc_element = item.find_element(By.CSS_SELECTOR, 'p.mb-1')
                    repo_data['description'] = desc_element.text.strip()
                except:
                    repo_data['description'] = ''
                
                # Stars
                try:
                    star_element = item.find_element(By.XPATH, './/a[contains(@href, "/stargazers")]')
                    repo_data['stars'] = star_element.text.strip()
                except:
                    pass
                
                # Language
                try:
                    lang_element = item.find_element(By.CSS_SELECTOR, 'span[itemprop="programmingLanguage"]')
                    repo_data['language'] = lang_element.text.strip()
                except:
                    pass
                
                results.append(repo_data)
        
        except Exception as e:
            print(f"Error parsing search results: {e}")
        
        return results
    
    def take_screenshot(self, url, filename):
        """Take a screenshot of a GitHub page."""
        self.driver.get(url)
        time.sleep(2)
        self.driver.save_screenshot(filename)
        print(f"Screenshot saved to {filename}")
    
    def save_to_json(self, data, filename):
        """Save data to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")
    
    def close(self):
        """Close the browser."""
        self.driver.quit()


def main():
    """Example usage of the Selenium scraper."""
    scraper = GitHubSeleniumScraper(headless=True)
    
    try:
        # Scrape trending repositories
        print("--- Scraping Trending Repositories ---")
        trending = scraper.scrape_trending_page(language='python', since='daily')
        print(f"Found {len(trending)} trending Python repositories")
        for i, repo in enumerate(trending[:5], 1):
            print(f"{i}. {repo.get('name')}")
            print(f"   Description: {repo.get('description', 'N/A')[:60]}...")
            print(f"   Stars today: {repo.get('stars_today', 'N/A')}")
        
        # Scrape user overview
        print("\n--- Scraping User Overview ---")
        user_data = scraper.scrape_user_overview('kennethreitz')
        print(f"Username: {user_data.get('username')}")
        print(f"Contributions: {user_data.get('contributions', 'N/A')}")
        if 'pinned_repos' in user_data:
            print(f"Pinned repositories: {len(user_data['pinned_repos'])}")
        
        # Search repositories
        print("\n--- Searching Repositories ---")
        search_results = scraper.search_repositories('deep learning pytorch', max_results=5)
        print(f"Found {len(search_results)} repositories")
        for repo in search_results:
            print(f"- {repo.get('full_name')} ({repo.get('stars', 'N/A')} stars)")
        
        # Save data
        scraper.save_to_json(trending, 'selenium_trending_repos.json')
        
        # Take a screenshot (optional)
        # scraper.take_screenshot('https://github.com/trending', 'trending_screenshot.png')
        
    finally:
        scraper.close()


if __name__ == '__main__':
    main()
