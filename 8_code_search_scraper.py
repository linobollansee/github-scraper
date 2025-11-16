"""
GitHub Code Search Scraper
============================
Advanced code search across GitHub repositories using the Search API.
Find code snippets, functions, classes, and specific patterns across millions of repos.

Search Capabilities:
- Search by language, filename, extension
- Search in specific repositories or users
- Search by file path
- Use qualifiers like size, stars, forks
- Regular expressions (limited)

Use Cases:
- Find implementation examples
- Security audits (finding vulnerabilities)
- License compliance checks
- API usage analysis
- Code pattern research
"""

import requests
import os
from dotenv import load_dotenv
import json
import time

load_dotenv()

class GitHubCodeSearchScraper:
    def __init__(self, token=None):
        """Initialize with GitHub token (recommended for better rate limits)."""
        self.token = token or os.getenv('GITHUB_TOKEN')
        self.base_url = 'https://api.github.com'
        self.headers = {
            'Accept': 'application/vnd.github.v3+json',
        }
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'
    
    def search_code(self, query, sort='indexed', order='desc', per_page=30):
        """
        Search for code across GitHub.
        
        Query qualifiers:
        - language:python
        - extension:js
        - filename:config
        - repo:owner/name
        - user:username
        - path:src/
        - size:>1000
        """
        url = f'{self.base_url}/search/code'
        params = {
            'q': query,
            'sort': sort,
            'order': order,
            'per_page': per_page
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error searching code: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response: {e.response.text}")
            return None
    
    def search_by_function_name(self, function_name, language=None):
        """Search for a specific function name."""
        query = f'"{function_name}" in:file'
        
        if language:
            query += f' language:{language}'
        
        return self.search_code(query)
    
    def search_by_import_statement(self, import_statement, language='python'):
        """Find repositories using specific imports/libraries."""
        query = f'"{import_statement}" in:file language:{language}'
        return self.search_code(query)
    
    def search_api_usage(self, api_pattern, language=None):
        """Search for specific API usage patterns."""
        query = f'{api_pattern} in:file'
        
        if language:
            query += f' language:{language}'
        
        return self.search_code(query)
    
    def search_in_repository(self, owner, repo, search_term):
        """Search code within a specific repository."""
        query = f'{search_term} repo:{owner}/{repo}'
        return self.search_code(query)
    
    def search_by_extension(self, search_term, extension):
        """Search in files with specific extension."""
        query = f'{search_term} extension:{extension}'
        return self.search_code(query)
    
    def search_configuration_files(self, config_type):
        """
        Search for configuration files.
        Examples: .env, config.json, settings.py, docker-compose.yml
        """
        query = f'filename:{config_type}'
        return self.search_code(query)
    
    def find_vulnerable_code(self, vulnerability_pattern, language=None):
        """
        Search for potentially vulnerable code patterns.
        Example: SQL injection patterns, hardcoded credentials, etc.
        """
        query = f'{vulnerability_pattern} in:file'
        
        if language:
            query += f' language:{language}'
        
        return self.search_code(query)
    
    def search_license_files(self, license_type=None):
        """Search for license files."""
        if license_type:
            query = f'{license_type} filename:LICENSE'
        else:
            query = 'filename:LICENSE'
        
        return self.search_code(query)
    
    def advanced_search(self, **kwargs):
        """
        Build advanced search query from parameters.
        
        Parameters:
        - term: Search term
        - language: Programming language
        - extension: File extension
        - filename: Specific filename
        - path: File path
        - repo: Repository (owner/name)
        - user: Username
        - org: Organization
        - size: File size (>1000, <5000, 1000..5000)
        - stars: Repository stars (>100)
        - forks: Repository forks (>50)
        """
        query_parts = []
        
        if 'term' in kwargs:
            query_parts.append(kwargs['term'])
        
        # Add qualifiers
        qualifiers = {
            'language': 'language',
            'extension': 'extension',
            'filename': 'filename',
            'path': 'path',
            'repo': 'repo',
            'user': 'user',
            'org': 'org',
            'size': 'size',
            'stars': 'stars',
            'forks': 'forks'
        }
        
        for param, qualifier in qualifiers.items():
            if param in kwargs:
                query_parts.append(f'{qualifier}:{kwargs[param]}')
        
        query = ' '.join(query_parts)
        return self.search_code(query)
    
    def get_file_content(self, url):
        """Get the raw content of a file from search results."""
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Error fetching file content: {e}")
            return None
    
    def analyze_search_results(self, results):
        """Analyze search results to extract useful statistics."""
        if not results or 'items' not in results:
            return None
        
        analysis = {
            'total_count': results.get('total_count', 0),
            'items_returned': len(results['items']),
            'repositories': set(),
            'languages': set(),
            'file_types': set(),
            'top_repositories': {}
        }
        
        repo_counts = {}
        
        for item in results['items']:
            repo_name = item['repository']['full_name']
            analysis['repositories'].add(repo_name)
            
            # Count occurrences per repo
            repo_counts[repo_name] = repo_counts.get(repo_name, 0) + 1
            
            # Track languages
            if item['repository'].get('language'):
                analysis['languages'].add(item['repository']['language'])
            
            # Track file extensions
            if '.' in item['name']:
                ext = item['name'].split('.')[-1]
                analysis['file_types'].add(ext)
        
        # Get top repositories
        sorted_repos = sorted(repo_counts.items(), key=lambda x: x[1], reverse=True)
        analysis['top_repositories'] = dict(sorted_repos[:10])
        
        # Convert sets to lists for JSON serialization
        analysis['repositories'] = list(analysis['repositories'])
        analysis['languages'] = list(analysis['languages'])
        analysis['file_types'] = list(analysis['file_types'])
        
        return analysis
    
    def save_to_json(self, data, filename):
        """Save data to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")


def main():
    """Example usage of the code search scraper."""
    scraper = GitHubCodeSearchScraper()
    
    # Search for function usage
    print("--- Searching for asyncio usage ---")
    results = scraper.search_by_import_statement('import asyncio', language='python')
    if results:
        print(f"Total matches: {results.get('total_count', 0)}")
        print(f"Showing: {len(results.get('items', []))} results")
        for item in results['items'][:3]:
            print(f"- {item['repository']['full_name']}/{item['path']}")
    
    time.sleep(2)  # Respect rate limits
    
    # Search for API usage
    print("\n--- Searching for React useState usage ---")
    results = scraper.search_api_usage('useState', language='javascript')
    if results:
        print(f"Total matches: {results.get('total_count', 0)}")
        for item in results['items'][:3]:
            print(f"- {item['repository']['full_name']}/{item['name']}")
    
    time.sleep(2)
    
    # Search configuration files
    print("\n--- Searching for docker-compose.yml files ---")
    results = scraper.search_configuration_files('docker-compose.yml')
    if results:
        print(f"Found {results.get('total_count', 0)} docker-compose files")
        for item in results['items'][:3]:
            print(f"- {item['repository']['full_name']}")
    
    time.sleep(2)
    
    # Advanced search
    print("\n--- Advanced Search: Machine Learning in Python ---")
    results = scraper.advanced_search(
        term='machine learning',
        language='python',
        stars='>1000',
        extension='py'
    )
    if results:
        print(f"Total matches: {results.get('total_count', 0)}")
        
        # Analyze results
        analysis = scraper.analyze_search_results(results)
        if analysis:
            print(f"Unique repositories: {len(analysis['repositories'])}")
            print(f"Languages: {analysis['languages']}")
            print(f"Top repositories: {list(analysis['top_repositories'].keys())[:3]}")
    
    # Search in specific repository
    print("\n--- Searching in django/django ---")
    results = scraper.search_in_repository('django', 'django', 'class Meta')
    if results:
        print(f"Found {len(results.get('items', []))} matches")
        for item in results['items'][:3]:
            print(f"- {item['path']}")
    
    # Save results
    if results:
        scraper.save_to_json(results, 'code_search_results.json')


if __name__ == '__main__':
    main()
