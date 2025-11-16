"""
GitHub User Activity & Events Scraper
=======================================
Tracks user events and activity timelines using the GitHub Events API.
This scraper can monitor various user actions like pushes, issues, PRs, etc.

Event Types:
- PushEvent: Code pushes
- CreateEvent: Branch/tag creation
- IssuesEvent: Issue activity
- PullRequestEvent: PR activity
- WatchEvent: Repository starring
- ForkEvent: Repository forks
- And many more...

Use Cases:
- Monitor developer activity
- Track contribution patterns
- Build activity dashboards
- Analyze collaboration networks
"""

import requests
import os
from dotenv import load_dotenv
import json
from datetime import datetime, timedelta
from collections import Counter

load_dotenv()

class GitHubActivityScraper:
    def __init__(self, token=None):
        """Initialize with optional GitHub token."""
        self.token = token or os.getenv('GITHUB_TOKEN')
        self.base_url = 'https://api.github.com'
        self.headers = {
            'Accept': 'application/vnd.github.v3+json',
        }
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'
    
    def get_user_events(self, username, per_page=30):
        """Get public events performed by a user."""
        url = f'{self.base_url}/users/{username}/events/public'
        params = {'per_page': per_page}
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching events: {e}")
            return []
    
    def get_user_received_events(self, username, per_page=30):
        """Get events received by a user (events on their repos)."""
        url = f'{self.base_url}/users/{username}/received_events/public'
        params = {'per_page': per_page}
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching received events: {e}")
            return []
    
    def get_repository_events(self, owner, repo):
        """Get events for a specific repository."""
        url = f'{self.base_url}/repos/{owner}/{repo}/events'
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching repo events: {e}")
            return []
    
    def analyze_user_activity(self, username):
        """Analyze a user's activity patterns."""
        events = self.get_user_events(username, per_page=100)
        
        if not events:
            return None
        
        analysis = {
            'username': username,
            'total_events': len(events),
            'event_types': {},
            'repositories': {},
            'languages': set(),
            'recent_activity': []
        }
        
        event_types = Counter()
        repositories = Counter()
        
        for event in events:
            # Count event types
            event_type = event['type']
            event_types[event_type] += 1
            
            # Track repositories
            if 'repo' in event:
                repo_name = event['repo']['name']
                repositories[repo_name] += 1
            
            # Parse event details
            created_at = event.get('created_at', '')
            
            if event_type == 'PushEvent':
                commits = event.get('payload', {}).get('commits', [])
                analysis['recent_activity'].append({
                    'type': 'Push',
                    'repo': event['repo']['name'],
                    'commits': len(commits),
                    'time': created_at
                })
            
            elif event_type == 'CreateEvent':
                ref_type = event.get('payload', {}).get('ref_type', 'unknown')
                analysis['recent_activity'].append({
                    'type': f'Created {ref_type}',
                    'repo': event['repo']['name'],
                    'time': created_at
                })
            
            elif event_type == 'IssuesEvent':
                action = event.get('payload', {}).get('action', 'unknown')
                analysis['recent_activity'].append({
                    'type': f'Issue {action}',
                    'repo': event['repo']['name'],
                    'time': created_at
                })
            
            elif event_type == 'PullRequestEvent':
                action = event.get('payload', {}).get('action', 'unknown')
                analysis['recent_activity'].append({
                    'type': f'PR {action}',
                    'repo': event['repo']['name'],
                    'time': created_at
                })
            
            elif event_type == 'WatchEvent':
                analysis['recent_activity'].append({
                    'type': 'Starred',
                    'repo': event['repo']['name'],
                    'time': created_at
                })
        
        analysis['event_types'] = dict(event_types)
        analysis['top_repositories'] = dict(repositories.most_common(10))
        
        return analysis
    
    def get_organization_events(self, org_name, username=None):
        """Get public events for an organization."""
        if username:
            url = f'{self.base_url}/users/{username}/events/orgs/{org_name}'
        else:
            url = f'{self.base_url}/orgs/{org_name}/events'
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching org events: {e}")
            return []
    
    def track_repository_activity(self, owner, repo):
        """Track detailed repository activity."""
        events = self.get_repository_events(owner, repo)
        
        if not events:
            return None
        
        activity = {
            'repository': f'{owner}/{repo}',
            'total_events': len(events),
            'event_summary': {},
            'contributors': set(),
            'recent_events': []
        }
        
        event_counts = Counter()
        
        for event in events[:20]:  # Last 20 events
            event_type = event['type']
            event_counts[event_type] += 1
            
            actor = event.get('actor', {}).get('login', 'Unknown')
            activity['contributors'].add(actor)
            
            activity['recent_events'].append({
                'type': event_type,
                'actor': actor,
                'created_at': event.get('created_at', '')
            })
        
        activity['event_summary'] = dict(event_counts)
        activity['unique_contributors'] = len(activity['contributors'])
        activity['contributors'] = list(activity['contributors'])
        
        return activity
    
    def compare_users_activity(self, usernames):
        """Compare activity levels of multiple users."""
        comparison = {}
        
        for username in usernames:
            print(f"Analyzing {username}...")
            events = self.get_user_events(username, per_page=100)
            
            if events:
                event_types = Counter(event['type'] for event in events)
                
                comparison[username] = {
                    'total_events': len(events),
                    'event_breakdown': dict(event_types),
                    'push_events': event_types.get('PushEvent', 0),
                    'pr_events': event_types.get('PullRequestEvent', 0),
                    'issue_events': event_types.get('IssuesEvent', 0),
                }
        
        return comparison
    
    def save_to_json(self, data, filename):
        """Save data to JSON file."""
        # Convert sets to lists for JSON serialization
        def convert_sets(obj):
            if isinstance(obj, set):
                return list(obj)
            elif isinstance(obj, dict):
                return {k: convert_sets(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_sets(item) for item in obj]
            return obj
        
        data = convert_sets(data)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")


def main():
    """Example usage of the activity scraper."""
    scraper = GitHubActivityScraper()
    
    # Get user events
    print("--- User Public Events ---")
    events = scraper.get_user_events('torvalds', per_page=10)
    print(f"Found {len(events)} recent events")
    for event in events[:5]:
        print(f"- {event['type']}: {event['repo']['name']} at {event['created_at']}")
    
    # Analyze user activity
    print("\n--- User Activity Analysis ---")
    analysis = scraper.analyze_user_activity('gvanrossum')
    if analysis:
        print(f"Total events: {analysis['total_events']}")
        print(f"Event types: {analysis['event_types']}")
        print(f"Top repositories: {list(analysis['top_repositories'].keys())[:3]}")
        print(f"Recent activities: {len(analysis['recent_activity'])}")
    
    # Track repository activity
    print("\n--- Repository Activity ---")
    repo_activity = scraper.track_repository_activity('microsoft', 'vscode')
    if repo_activity:
        print(f"Total events: {repo_activity['total_events']}")
        print(f"Unique contributors: {repo_activity['unique_contributors']}")
        print(f"Event summary: {repo_activity['event_summary']}")
    
    # Compare users
    print("\n--- Comparing Multiple Users ---")
    comparison = scraper.compare_users_activity(['gvanrossum', 'torvalds', 'gaearon'])
    for user, stats in comparison.items():
        print(f"{user}:")
        print(f"  Total events: {stats['total_events']}")
        print(f"  Pushes: {stats['push_events']}, PRs: {stats['pr_events']}, Issues: {stats['issue_events']}")
    
    # Save data
    if analysis:
        scraper.save_to_json(analysis, 'user_activity_analysis.json')


if __name__ == '__main__':
    main()
