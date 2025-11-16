"""
GitHub RSS Feed Scraper
========================
Uses GitHub's RSS/Atom feeds to track activity without using API calls.
GitHub provides RSS feeds for various activities like commits, releases, tags, etc.

Available Feeds:
- User activity: github.com/{username}.atom
- Repository commits: github.com/{owner}/{repo}/commits.atom
- Repository releases: github.com/{owner}/{repo}/releases.atom
- Repository tags: github.com/{owner}/{repo}/tags.atom
- Private feed (requires token): github.com/{user}.private.atom?token={token}

Advantages:
- No authentication required (for public feeds)
- No rate limits
- Simple XML/Atom format
- Real-time activity tracking
"""

import feedparser
import json
from datetime import datetime
import requests

class GitHubRSSFeedScraper:
    def __init__(self):
        """Initialize the RSS feed scraper."""
        self.base_url = 'https://github.com'
    
    def parse_feed(self, url):
        """Parse an RSS/Atom feed from GitHub."""
        try:
            feed = feedparser.parse(url)
            if feed.bozo:  # Check if parsing had errors
                print(f"Warning: Feed parsing had errors for {url}")
            return feed
        except Exception as e:
            print(f"Error parsing feed {url}: {e}")
            return None
    
    def get_user_activity(self, username):
        """Get a user's public activity feed."""
        url = f'{self.base_url}/{username}.atom'
        feed = self.parse_feed(url)
        
        if not feed or not feed.entries:
            return []
        
        activities = []
        for entry in feed.entries:
            activity = {
                'title': entry.title,
                'link': entry.link,
                'published': entry.published,
                'updated': entry.updated,
                'id': entry.id,
                'author': entry.author if hasattr(entry, 'author') else username
            }
            
            # Extract summary/content
            if hasattr(entry, 'summary'):
                activity['summary'] = entry.summary
            
            activities.append(activity)
        
        return activities
    
    def get_repository_commits(self, owner, repo, branch='master'):
        """Get recent commits from a repository."""
        url = f'{self.base_url}/{owner}/{repo}/commits/{branch}.atom'
        feed = self.parse_feed(url)
        
        if not feed or not feed.entries:
            # Try with 'main' branch if 'master' fails
            if branch == 'master':
                return self.get_repository_commits(owner, repo, 'main')
            return []
        
        commits = []
        for entry in feed.entries:
            commit = {
                'title': entry.title,
                'link': entry.link,
                'published': entry.published,
                'updated': entry.updated,
                'id': entry.id,
                'author': entry.author if hasattr(entry, 'author') else 'Unknown'
            }
            
            # Extract commit details
            if hasattr(entry, 'content'):
                commit['content'] = entry.content[0].value if entry.content else ''
            
            commits.append(commit)
        
        return commits
    
    def get_repository_releases(self, owner, repo):
        """Get repository releases."""
        url = f'{self.base_url}/{owner}/{repo}/releases.atom'
        feed = self.parse_feed(url)
        
        if not feed or not feed.entries:
            return []
        
        releases = []
        for entry in feed.entries:
            release = {
                'title': entry.title,
                'link': entry.link,
                'published': entry.published,
                'updated': entry.updated,
                'id': entry.id
            }
            
            # Extract release notes
            if hasattr(entry, 'content'):
                release['notes'] = entry.content[0].value if entry.content else ''
            elif hasattr(entry, 'summary'):
                release['notes'] = entry.summary
            
            releases.append(release)
        
        return releases
    
    def get_repository_tags(self, owner, repo):
        """Get repository tags."""
        url = f'{self.base_url}/{owner}/{repo}/tags.atom'
        feed = self.parse_feed(url)
        
        if not feed or not feed.entries:
            return []
        
        tags = []
        for entry in feed.entries:
            tag = {
                'title': entry.title,
                'link': entry.link,
                'published': entry.published,
                'updated': entry.updated,
                'id': entry.id
            }
            tags.append(tag)
        
        return tags
    
    def monitor_multiple_repos(self, repositories):
        """Monitor multiple repositories for new releases."""
        results = {}
        
        for repo_string in repositories:
            try:
                owner, repo = repo_string.split('/')
                print(f"Checking {owner}/{repo}...")
                
                releases = self.get_repository_releases(owner, repo)
                if releases:
                    results[repo_string] = {
                        'latest_release': releases[0],
                        'total_releases_in_feed': len(releases)
                    }
            except ValueError:
                print(f"Invalid repository format: {repo_string}")
            except Exception as e:
                print(f"Error monitoring {repo_string}: {e}")
        
        return results
    
    def get_organization_activity(self, org_name):
        """Get public activity for an organization."""
        # Organizations also have atom feeds
        url = f'{self.base_url}/{org_name}.atom'
        feed = self.parse_feed(url)
        
        if not feed or not feed.entries:
            return []
        
        activities = []
        for entry in feed.entries:
            activity = {
                'title': entry.title,
                'link': entry.link,
                'published': entry.published,
                'organization': org_name
            }
            activities.append(activity)
        
        return activities
    
    def save_to_json(self, data, filename):
        """Save data to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")


def main():
    """Example usage of the RSS feed scraper."""
    scraper = GitHubRSSFeedScraper()
    
    # Get user activity
    print("--- User Activity Feed ---")
    activities = scraper.get_user_activity('guido')
    print(f"Found {len(activities)} activities")
    for activity in activities[:3]:
        print(f"- {activity['title']}")
        print(f"  Published: {activity['published']}")
    
    # Get repository commits
    print("\n--- Repository Commits ---")
    commits = scraper.get_repository_commits('python', 'cpython', 'main')
    print(f"Found {len(commits)} recent commits")
    for commit in commits[:3]:
        print(f"- {commit['title']}")
        print(f"  Author: {commit['author']}")
    
    # Get repository releases
    print("\n--- Repository Releases ---")
    releases = scraper.get_repository_releases('nodejs', 'node')
    print(f"Found {len(releases)} releases")
    for release in releases[:3]:
        print(f"- {release['title']}")
        print(f"  Published: {release['published']}")
    
    # Monitor multiple repositories
    print("\n--- Monitoring Multiple Repositories ---")
    repos_to_monitor = [
        'django/django',
        'flask/flask',
        'fastapi/fastapi'
    ]
    monitoring_results = scraper.monitor_multiple_repos(repos_to_monitor)
    for repo, data in monitoring_results.items():
        print(f"{repo}:")
        print(f"  Latest: {data['latest_release']['title']}")
    
    # Get organization activity
    print("\n--- Organization Activity ---")
    org_activities = scraper.get_organization_activity('github')
    print(f"Found {len(org_activities)} organization activities")
    for activity in org_activities[:3]:
        print(f"- {activity['title']}")
    
    # Save data
    scraper.save_to_json(activities, 'rss_user_activity.json')


if __name__ == '__main__':
    main()
