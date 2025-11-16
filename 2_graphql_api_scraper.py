"""
GitHub GraphQL API Scraper
============================
Uses GitHub's GraphQL API v4 for more efficient and flexible queries.
GraphQL allows you to request exactly the data you need in a single request.

Advantages over REST:
- Fetch multiple resources in one request
- Get only the fields you need
- Avoid over-fetching and under-fetching
- Faster and more efficient

Rate Limits:
- 5,000 points per hour (queries cost different amounts)
"""

import requests
import os
from dotenv import load_dotenv
import json

load_dotenv()

class GitHubGraphQLScraper:
    def __init__(self, token=None):
        """Initialize with GitHub token (required for GraphQL API)."""
        self.token = token or os.getenv('GITHUB_TOKEN')
        if not self.token:
            raise ValueError("GitHub token is required for GraphQL API")
        
        self.endpoint = 'https://api.github.com/graphql'
        self.headers = {
            'Authorization': f'bearer {self.token}',
            'Content-Type': 'application/json'
        }
    
    def execute_query(self, query, variables=None):
        """Execute a GraphQL query."""
        payload = {'query': query}
        if variables:
            payload['variables'] = variables
        
        response = requests.post(self.endpoint, json=payload, headers=self.headers)
        
        if response.status_code == 200:
            result = response.json()
            if 'errors' in result:
                print(f"GraphQL Errors: {result['errors']}")
                return None
            return result['data']
        else:
            print(f"HTTP Error: {response.status_code}")
            return None
    
    def get_repository_details(self, owner, name):
        """Get comprehensive repository details including issues and PRs."""
        query = """
        query($owner: String!, $name: String!) {
          repository(owner: $owner, name: $name) {
            name
            description
            stargazerCount
            forkCount
            watchers {
              totalCount
            }
            issues(states: OPEN) {
              totalCount
            }
            pullRequests(states: OPEN) {
              totalCount
            }
            primaryLanguage {
              name
            }
            languages(first: 5) {
              edges {
                node {
                  name
                }
                size
              }
            }
            defaultBranchRef {
              target {
                ... on Commit {
                  history {
                    totalCount
                  }
                }
              }
            }
            licenseInfo {
              name
            }
            createdAt
            updatedAt
          }
        }
        """
        variables = {'owner': owner, 'name': name}
        return self.execute_query(query, variables)
    
    def get_user_profile(self, username):
        """Get user profile with repositories and contributions."""
        query = """
        query($login: String!) {
          user(login: $login) {
            login
            name
            bio
            company
            location
            email
            websiteUrl
            createdAt
            followers {
              totalCount
            }
            following {
              totalCount
            }
            repositories(first: 10, orderBy: {field: STARGAZERS, direction: DESC}) {
              totalCount
              nodes {
                name
                stargazerCount
                forkCount
                description
                primaryLanguage {
                  name
                }
              }
            }
            contributionsCollection {
              contributionCalendar {
                totalContributions
              }
            }
          }
        }
        """
        variables = {'login': username}
        return self.execute_query(query, variables)
    
    def search_repositories(self, query_string, first=10):
        """Search repositories with detailed information."""
        query = """
        query($queryString: String!, $first: Int!) {
          search(query: $queryString, type: REPOSITORY, first: $first) {
            repositoryCount
            edges {
              node {
                ... on Repository {
                  name
                  owner {
                    login
                  }
                  description
                  stargazerCount
                  forkCount
                  primaryLanguage {
                    name
                  }
                  createdAt
                  updatedAt
                  url
                }
              }
            }
          }
        }
        """
        variables = {'queryString': query_string, 'first': first}
        return self.execute_query(query, variables)
    
    def get_trending_repositories(self, language=None, days=7):
        """Get trending repositories based on recent stars."""
        from datetime import datetime, timedelta
        
        date_threshold = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        query_string = f'stars:>100 created:>{date_threshold}'
        
        if language:
            query_string += f' language:{language}'
        
        query_string += ' sort:stars-desc'
        
        return self.search_repositories(query_string, first=20)
    
    def get_rate_limit(self):
        """Check GraphQL API rate limit."""
        query = """
        query {
          rateLimit {
            limit
            cost
            remaining
            resetAt
          }
        }
        """
        return self.execute_query(query)
    
    def save_to_json(self, data, filename):
        """Save data to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")


def main():
    """Example usage of the GraphQL scraper."""
    try:
        scraper = GitHubGraphQLScraper()
        
        # Check rate limit
        print("--- Rate Limit Status ---")
        rate_limit = scraper.get_rate_limit()
        if rate_limit:
            print(f"Remaining: {rate_limit['rateLimit']['remaining']}/{rate_limit['rateLimit']['limit']}")
        
        # Get repository details
        print("\n--- Repository Details ---")
        repo_data = scraper.get_repository_details('facebook', 'react')
        if repo_data and repo_data['repository']:
            repo = repo_data['repository']
            print(f"Name: {repo['name']}")
            print(f"Stars: {repo['stargazerCount']}")
            print(f"Forks: {repo['forkCount']}")
            print(f"Open Issues: {repo['issues']['totalCount']}")
            print(f"Open PRs: {repo['pullRequests']['totalCount']}")
            print(f"Total Commits: {repo['defaultBranchRef']['target']['history']['totalCount']}")
        
        # Get user profile
        print("\n--- User Profile ---")
        user_data = scraper.get_user_profile('gvanrossum')
        if user_data and user_data['user']:
            user = user_data['user']
            print(f"Name: {user['name']}")
            print(f"Bio: {user['bio']}")
            print(f"Followers: {user['followers']['totalCount']}")
            print(f"Public Repos: {user['repositories']['totalCount']}")
            print(f"Total Contributions: {user['contributionsCollection']['contributionCalendar']['totalContributions']}")
        
        # Search repositories
        print("\n--- Search: Rust Web Frameworks ---")
        search_results = scraper.search_repositories('language:rust web framework', first=5)
        if search_results and search_results['search']:
            print(f"Total found: {search_results['search']['repositoryCount']}")
            for edge in search_results['search']['edges']:
                repo = edge['node']
                print(f"- {repo['owner']['login']}/{repo['name']} (⭐ {repo['stargazerCount']})")
        
        # Get trending repositories
        print("\n--- Trending Python Repositories ---")
        trending = scraper.get_trending_repositories('python', days=30)
        if trending and trending['search']:
            for edge in trending['search']['edges'][:5]:
                repo = edge['node']
                print(f"- {repo['owner']['login']}/{repo['name']} (⭐ {repo['stargazerCount']})")
        
        # Save data
        if search_results:
            scraper.save_to_json(search_results, 'graphql_search_results.json')
        
    except ValueError as e:
        print(f"Error: {e}")
        print("Please set GITHUB_TOKEN in your .env file")


if __name__ == '__main__':
    main()
