"""
GitHub BeautifulSoup Web Scraper
==================================
Traditional HTML parsing approach using BeautifulSoup to scrape GitHub's web pages.
This method parses the HTML structure directly without using the API.

Use Cases:
- When you don't have an API token
- Scraping data not available through API
- Educational purposes to understand web scraping

Limitations:
- Subject to breaking if GitHub changes HTML structure
- Slower than API methods
- No rate limit information
- Less reliable than official APIs

Note: Respect GitHub's robots.txt and terms of service.
"""

import requests
from bs4 import BeautifulSoup
import json
import time

class GitHubBeautifulSoupScraper:
    def __init__(self):
        """Initialize the scraper with headers to mimic a browser."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
        self.base_url = 'https://github.com'
    
    def get_page(self, url):
        """Fetch and parse a GitHub page."""
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.exceptions.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def scrape_repository(self, owner, repo):
        """Scrape repository information from the main repo page."""
        url = f'{self.base_url}/{owner}/{repo}'
        soup = self.get_page(url)
        
        if not soup:
            return None
        
        data = {
            'full_name': f'{owner}/{repo}',
            'url': url,
        }
        
        # Try to extract repository description
        try:
            about_section = soup.find('p', class_='f4')
            if about_section:
                data['description'] = about_section.get_text(strip=True)
        except:
            pass
        
        # Extract repository stats (stars, forks, watchers)
        try:
            # Stars
            star_element = soup.find('a', href=f'/{owner}/{repo}/stargazers')
            if star_element:
                star_count = star_element.find('strong')
                if star_count:
                    data['stars'] = star_count.get_text(strip=True)
            
            # Forks
            fork_element = soup.find('a', href=f'/{owner}/{repo}/forks')
            if fork_element:
                fork_count = fork_element.find('strong')
                if fork_count:
                    data['forks'] = fork_count.get_text(strip=True)
        except:
            pass
        
        # Extract topics/tags
        try:
            topics = []
            topic_elements = soup.find_all('a', class_='topic-tag')
            for topic in topic_elements:
                topics.append(topic.get_text(strip=True))
            if topics:
                data['topics'] = topics
        except:
            pass
        
        # Extract primary language
        try:
            lang_element = soup.find('span', {'itemprop': 'programmingLanguage'})
            if lang_element:
                data['language'] = lang_element.get_text(strip=True)
        except:
            pass
        
        return data
    
    def scrape_user_profile(self, username):
        """Scrape user profile information."""
        url = f'{self.base_url}/{username}'
        soup = self.get_page(url)
        
        if not soup:
            return None
        
        data = {
            'username': username,
            'url': url,
        }
        
        # Extract full name
        try:
            name_element = soup.find('span', {'itemprop': 'name'})
            if name_element:
                data['name'] = name_element.get_text(strip=True)
        except:
            pass
        
        # Extract bio
        try:
            bio_element = soup.find('div', class_='p-note')
            if bio_element:
                data['bio'] = bio_element.get_text(strip=True)
        except:
            pass
        
        # Extract followers/following counts
        try:
            follower_element = soup.find('a', href=f'/{username}?tab=followers')
            if follower_element:
                follower_span = follower_element.find('span', class_='text-bold')
                if follower_span:
                    data['followers'] = follower_span.get_text(strip=True)
            
            following_element = soup.find('a', href=f'/{username}?tab=following')
            if following_element:
                following_span = following_element.find('span', class_='text-bold')
                if following_span:
                    data['following'] = following_span.get_text(strip=True)
        except:
            pass
        
        # Extract pinned repositories
        try:
            pinned_repos = []
            pinned_items = soup.find_all('div', class_='pinned-item-list-item')
            for item in pinned_items:
                repo_link = item.find('a', class_='text-bold')
                if repo_link:
                    repo_name = repo_link.get_text(strip=True)
                    
                    # Get description if available
                    desc_element = item.find('p', class_='pinned-item-desc')
                    description = desc_element.get_text(strip=True) if desc_element else ''
                    
                    pinned_repos.append({
                        'name': repo_name,
                        'description': description
                    })
            
            if pinned_repos:
                data['pinned_repositories'] = pinned_repos
        except:
            pass
        
        return data
    
    def scrape_repository_commits(self, owner, repo, branch='main'):
        """Scrape recent commits from a repository."""
        url = f'{self.base_url}/{owner}/{repo}/commits/{branch}'
        soup = self.get_page(url)
        
        if not soup:
            return []
        
        commits = []
        try:
            commit_groups = soup.find_all('li', class_='Box-row')
            
            for commit in commit_groups[:10]:  # Get first 10 commits
                commit_data = {}
                
                # Commit message
                message_element = commit.find('a', class_='Link--primary')
                if message_element:
                    commit_data['message'] = message_element.get_text(strip=True)
                
                # Author
                author_element = commit.find('a', class_='commit-author')
                if author_element:
                    commit_data['author'] = author_element.get_text(strip=True)
                
                # Commit hash
                code_element = commit.find('span', class_='markdown-title')
                if code_element and code_element.find('a'):
                    commit_data['sha'] = code_element.find('a').get_text(strip=True)
                
                if commit_data:
                    commits.append(commit_data)
        except Exception as e:
            print(f"Error parsing commits: {e}")
        
        return commits
    
    def save_to_json(self, data, filename):
        """Save data to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")


def main():
    """Example usage of the BeautifulSoup scraper."""
    scraper = GitHubBeautifulSoupScraper()
    
    # Scrape repository information
    print("--- Scraping Repository ---")
    repo_data = scraper.scrape_repository('django', 'django')
    if repo_data:
        print(f"Repository: {repo_data.get('full_name')}")
        print(f"Description: {repo_data.get('description')}")
        print(f"Stars: {repo_data.get('stars')}")
        print(f"Language: {repo_data.get('language')}")
        print(f"Topics: {repo_data.get('topics')}")
    
    time.sleep(1)  # Be polite with requests
    
    # Scrape user profile
    print("\n--- Scraping User Profile ---")
    user_data = scraper.scrape_user_profile('sindresorhus')
    if user_data:
        print(f"Username: {user_data.get('username')}")
        print(f"Name: {user_data.get('name')}")
        print(f"Bio: {user_data.get('bio')}")
        print(f"Followers: {user_data.get('followers')}")
        if 'pinned_repositories' in user_data:
            print(f"Pinned Repos: {len(user_data['pinned_repositories'])}")
    
    time.sleep(1)
    
    # Scrape recent commits
    print("\n--- Scraping Recent Commits ---")
    commits = scraper.scrape_repository_commits('torvalds', 'linux', 'master')
    print(f"Found {len(commits)} recent commits")
    for i, commit in enumerate(commits[:3], 1):
        print(f"{i}. {commit.get('message', 'N/A')[:50]}... by {commit.get('author', 'N/A')}")
    
    # Save data
    if repo_data:
        scraper.save_to_json(repo_data, 'beautifulsoup_repo_data.json')


if __name__ == '__main__':
    main()
