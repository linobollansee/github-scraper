"""
GitHub Trending Repositories Scraper
======================================
Specialized scraper for GitHub's trending page to discover popular repositories.
Tracks daily, weekly, and monthly trending projects by programming language.

Use Cases:
- Discover popular new projects
- Track trending technologies
- Monitor language-specific trends
- Build trending repository dashboards

Note: GitHub's trending page uses dynamic content, this uses requests + BeautifulSoup
"""

import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import time

class GitHubTrendingScraper:
    def __init__(self):
        """Initialize the trending scraper."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
        self.base_url = 'https://github.com/trending'
    
    def get_trending(self, language='', since='daily', spoken_language=''):
        """
        Get trending repositories.
        
        Args:
            language: Programming language (e.g., 'python', 'javascript')
            since: Time range - 'daily', 'weekly', or 'monthly'
            spoken_language: Spoken language code (e.g., 'en', 'zh', 'es')
        """
        url = self.base_url
        
        if language:
            url += f'/{language}'
        
        params = {}
        if since:
            params['since'] = since
        if spoken_language:
            params['spoken_language_code'] = spoken_language
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return self._parse_trending_page(response.text)
        except requests.exceptions.RequestException as e:
            print(f"Error fetching trending page: {e}")
            return []
    
    def _parse_trending_page(self, html_content):
        """Parse the trending page HTML."""
        soup = BeautifulSoup(html_content, 'html.parser')
        trending_repos = []
        
        # Find all repository articles
        articles = soup.find_all('article', class_='Box-row')
        
        for article in articles:
            repo_data = {}
            
            # Repository name and owner
            try:
                h2 = article.find('h2')
                if h2:
                    link = h2.find('a')
                    if link:
                        repo_data['url'] = 'https://github.com' + link.get('href', '')
                        full_name = link.get('href', '').strip('/')
                        repo_data['full_name'] = full_name
                        
                        parts = full_name.split('/')
                        if len(parts) == 2:
                            repo_data['owner'] = parts[0]
                            repo_data['name'] = parts[1]
            except:
                continue
            
            # Description
            try:
                desc = article.find('p', class_='col-9')
                if desc:
                    repo_data['description'] = desc.get_text(strip=True)
            except:
                repo_data['description'] = ''
            
            # Language
            try:
                lang_span = article.find('span', {'itemprop': 'programmingLanguage'})
                if lang_span:
                    repo_data['language'] = lang_span.get_text(strip=True)
            except:
                repo_data['language'] = 'Unknown'
            
            # Total stars
            try:
                star_link = article.find('a', href=lambda x: x and '/stargazers' in x)
                if star_link:
                    star_text = star_link.get_text(strip=True)
                    repo_data['total_stars'] = star_text.replace(',', '')
            except:
                pass
            
            # Forks
            try:
                fork_link = article.find('a', href=lambda x: x and '/forks' in x)
                if fork_link:
                    fork_text = fork_link.get_text(strip=True)
                    repo_data['forks'] = fork_text.replace(',', '')
            except:
                pass
            
            # Stars today/this week/this month
            try:
                star_span = article.find('span', class_='d-inline-block float-sm-right')
                if star_span:
                    repo_data['stars_period'] = star_span.get_text(strip=True)
            except:
                pass
            
            # Built by (contributors)
            try:
                built_by = []
                built_by_section = article.find('span', string='Built by')
                if built_by_section:
                    parent = built_by_section.parent
                    avatars = parent.find_all('img', class_='avatar')
                    for avatar in avatars:
                        alt_text = avatar.get('alt', '')
                        if alt_text.startswith('@'):
                            built_by.append(alt_text[1:])
                
                if built_by:
                    repo_data['built_by'] = built_by
            except:
                pass
            
            if repo_data:
                trending_repos.append(repo_data)
        
        return trending_repos
    
    def get_trending_developers(self, language='', since='daily'):
        """Get trending developers."""
        url = 'https://github.com/trending/developers'
        
        if language:
            url += f'/{language}'
        
        params = {'since': since}
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return self._parse_trending_developers(response.text)
        except requests.exceptions.RequestException as e:
            print(f"Error fetching trending developers: {e}")
            return []
    
    def _parse_trending_developers(self, html_content):
        """Parse trending developers page."""
        soup = BeautifulSoup(html_content, 'html.parser')
        developers = []
        
        articles = soup.find_all('article', class_='Box-row')
        
        for article in articles:
            dev_data = {}
            
            # Username
            try:
                h2 = article.find('h1')
                if h2:
                    link = h2.find('a')
                    if link:
                        dev_data['username'] = link.get_text(strip=True)
                        dev_data['url'] = 'https://github.com' + link.get('href', '')
            except:
                continue
            
            # Name
            try:
                name_span = article.find('h1').find('span', class_='text-normal')
                if name_span:
                    dev_data['name'] = name_span.get_text(strip=True).strip('()')
            except:
                pass
            
            # Popular repository
            try:
                repo_article = article.find('article', class_='mt-2')
                if repo_article:
                    repo_link = repo_article.find('a')
                    if repo_link:
                        dev_data['popular_repo'] = {
                            'name': repo_link.get_text(strip=True),
                            'url': 'https://github.com' + repo_link.get('href', '')
                        }
                    
                    # Repository description
                    desc = repo_article.find('div', class_='f6')
                    if desc:
                        dev_data['popular_repo']['description'] = desc.get_text(strip=True)
            except:
                pass
            
            if dev_data:
                developers.append(dev_data)
        
        return developers
    
    def get_all_languages_trending(self, since='daily', limit=5):
        """Get trending repos for multiple popular languages."""
        languages = ['python', 'javascript', 'typescript', 'java', 'go', 'rust', 'c++', 'ruby']
        
        results = {}
        for lang in languages:
            print(f"Fetching trending for {lang}...")
            repos = self.get_trending(language=lang, since=since)
            results[lang] = repos[:limit]
            time.sleep(1)  # Be polite with requests
        
        return results
    
    def save_to_json(self, data, filename):
        """Save data to JSON file."""
        # Add metadata
        output = {
            'scraped_at': datetime.now().isoformat(),
            'data': data
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")


def main():
    """Example usage of the trending scraper."""
    scraper = GitHubTrendingScraper()
    
    # Get daily trending Python repositories
    print("--- Trending Python Repositories (Daily) ---")
    python_trending = scraper.get_trending(language='python', since='daily')
    print(f"Found {len(python_trending)} trending repositories")
    for i, repo in enumerate(python_trending[:5], 1):
        print(f"{i}. {repo.get('full_name')}")
        print(f"   Description: {repo.get('description', 'N/A')[:60]}...")
        print(f"   Language: {repo.get('language')}")
        print(f"   Stars: {repo.get('total_stars', 'N/A')} total, {repo.get('stars_period', 'N/A')}")
    
    # Get weekly trending JavaScript repositories
    print("\n--- Trending JavaScript Repositories (Weekly) ---")
    js_trending = scraper.get_trending(language='javascript', since='weekly')
    for i, repo in enumerate(js_trending[:3], 1):
        print(f"{i}. {repo.get('full_name')} - {repo.get('stars_period', 'N/A')}")
    
    # Get trending developers
    print("\n--- Trending Developers ---")
    trending_devs = scraper.get_trending_developers(since='daily')
    print(f"Found {len(trending_devs)} trending developers")
    for i, dev in enumerate(trending_devs[:5], 1):
        print(f"{i}. {dev.get('username')} ({dev.get('name', 'N/A')})")
        if 'popular_repo' in dev:
            print(f"   Popular repo: {dev['popular_repo'].get('name')}")
    
    # Get trending across multiple languages
    print("\n--- Multi-Language Trending Summary ---")
    multi_lang = scraper.get_all_languages_trending(since='daily', limit=3)
    for lang, repos in multi_lang.items():
        print(f"{lang.capitalize()}: {len(repos)} repos")
        if repos:
            print(f"  Top: {repos[0].get('full_name')}")
    
    # Save data
    scraper.save_to_json(python_trending, 'trending_python_repos.json')


if __name__ == '__main__':
    main()
