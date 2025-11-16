"""
GitHub REST API Scraper
========================
Uses GitHub's official REST API v3 to fetch repository data.
This is the most reliable and recommended approach for accessing GitHub data.

Features:
- Authenticated requests (higher rate limits)
- Structured JSON responses
- Pagination support
- Rate limit handling

Rate Limits:
- Authenticated: 5,000 requests/hour
- Unauthenticated: 60 requests/hour
"""

import requests
import os
from dotenv import load_dotenv
import json
from datetime import datetime

load_dotenv()

class GitHubRESTScraper:
    def __init__(self, token=None):
        """Initialize with optional GitHub token for authentication."""
        self.token = token or os.getenv('GITHUB_TOKEN')
        self.base_url = 'https://api.github.com'
        self.headers = {
            'Accept': 'application/vnd.github.v3+json',
        }
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'
    
    def get_rate_limit(self):
        """Check current API rate limit status."""
        response = requests.get(f'{self.base_url}/rate_limit', headers=self.headers)
        return response.json()
    
    def get_repository(self, owner, repo):
        """Fetch detailed information about a specific repository."""
        url = f'{self.base_url}/repos/{owner}/{repo}'
        response = requests.get(url, headers=self.headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error: {response.status_code} - {response.json().get('message', 'Unknown error')}")
            return None
    
    def get_user_repositories(self, username, per_page=30):
        """Fetch all public repositories for a user."""
        url = f'{self.base_url}/users/{username}/repos'
        params = {'per_page': per_page, 'sort': 'updated'}
        response = requests.get(url, headers=self.headers, params=params)
        
        if response.status_code == 200:
            return response.json()
        return []
    
    def get_repository_contributors(self, owner, repo):
        """Get all contributors for a repository."""
        url = f'{self.base_url}/repos/{owner}/{repo}/contributors'
        response = requests.get(url, headers=self.headers)
        
        if response.status_code == 200:
            return response.json()
        return []
    
    def search_repositories(self, query, sort='stars', per_page=30):
        """Search repositories by query string."""
        url = f'{self.base_url}/search/repositories'
        params = {
            'q': query,
            'sort': sort,
            'per_page': per_page
        }
        response = requests.get(url, headers=self.headers, params=params)
        
        if response.status_code == 200:
            return response.json()['items']
        return []
    
    def save_to_json(self, data, filename):
        """Save scraped data to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")


def main():
    """Example usage of the REST API scraper."""
    scraper = GitHubRESTScraper()
    
    # Check rate limit
    print("Checking rate limit...")
    rate_limit = scraper.get_rate_limit()
    print(f"Remaining requests: {rate_limit['rate']['remaining']}/{rate_limit['rate']['limit']}")
    
    # Get repository information
    print("\n--- Repository Information ---")
    repo_data = scraper.get_repository('microsoft', 'vscode')
    if repo_data:
        print(f"Name: {repo_data['name']}")
        print(f"Stars: {repo_data['stargazers_count']}")
        print(f"Forks: {repo_data['forks_count']}")
        print(f"Language: {repo_data['language']}")
        print(f"Description: {repo_data['description']}")
    
    # Search for Python machine learning repositories
    print("\n--- Searching for ML Repositories ---")
    ml_repos = scraper.search_repositories('machine learning language:python', sort='stars', per_page=5)
    for i, repo in enumerate(ml_repos, 1):
        print(f"{i}. {repo['full_name']} - ⭐ {repo['stargazers_count']}")
    
    # Get user repositories
    print("\n--- User Repositories ---")
    user_repos = scraper.get_user_repositories('torvalds', per_page=5)
    for repo in user_repos:
        print(f"- {repo['name']} ({repo['language']})")
    
    # Save data
    scraper.save_to_json(ml_repos, 'rest_api_ml_repos.json')


if __name__ == '__main__':
    main()
