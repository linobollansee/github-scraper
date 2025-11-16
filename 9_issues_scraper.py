"""
GitHub Issues & Pull Requests Scraper
=======================================
Comprehensive scraper for repository issues, pull requests, and discussions.
Track bug reports, feature requests, and community discussions.

Features:
- Search issues by state, labels, assignees
- Filter by milestone, author, mentions
- Track PR status and reviews
- Analyze issue/PR trends
- Monitor response times

Use Cases:
- Project management dashboards
- Bug tracking analysis
- Community engagement metrics
- Support ticket monitoring
- Release planning
"""

import requests
import os
from dotenv import load_dotenv
import json
from datetime import datetime, timedelta
from collections import Counter

load_dotenv()

class GitHubIssuesScraper:
    def __init__(self, token=None):
        """Initialize with optional GitHub token."""
        self.token = token or os.getenv('GITHUB_TOKEN')
        self.base_url = 'https://api.github.com'
        self.headers = {
            'Accept': 'application/vnd.github.v3+json',
        }
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'
    
    def get_repository_issues(self, owner, repo, state='open', labels=None, per_page=30):
        """
        Get issues for a repository.
        
        Args:
            state: 'open', 'closed', or 'all'
            labels: Comma-separated label names
        """
        url = f'{self.base_url}/repos/{owner}/{repo}/issues'
        params = {
            'state': state,
            'per_page': per_page,
            'sort': 'created',
            'direction': 'desc'
        }
        
        if labels:
            params['labels'] = labels
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            # Filter out pull requests (GitHub API returns PRs with issues)
            issues = [item for item in response.json() if 'pull_request' not in item]
            return issues
        except requests.exceptions.RequestException as e:
            print(f"Error fetching issues: {e}")
            return []
    
    def get_pull_requests(self, owner, repo, state='open', per_page=30):
        """Get pull requests for a repository."""
        url = f'{self.base_url}/repos/{owner}/{repo}/pulls'
        params = {
            'state': state,
            'per_page': per_page,
            'sort': 'created',
            'direction': 'desc'
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching pull requests: {e}")
            return []
    
    def get_issue_comments(self, owner, repo, issue_number):
        """Get all comments for a specific issue."""
        url = f'{self.base_url}/repos/{owner}/{repo}/issues/{issue_number}/comments'
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching comments: {e}")
            return []
    
    def get_pr_reviews(self, owner, repo, pr_number):
        """Get reviews for a pull request."""
        url = f'{self.base_url}/repos/{owner}/{repo}/pulls/{pr_number}/reviews'
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching reviews: {e}")
            return []
    
    def search_issues(self, query, sort='created', order='desc', per_page=30):
        """
        Search issues across GitHub.
        
        Query qualifiers:
        - is:issue, is:pr, is:open, is:closed
        - repo:owner/name
        - author:username
        - assignee:username
        - label:bug
        - created:>2024-01-01
        - comments:>10
        """
        url = f'{self.base_url}/search/issues'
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
            print(f"Error searching issues: {e}")
            return None
    
    def analyze_issue_metrics(self, owner, repo):
        """Analyze issue metrics for a repository."""
        # Get open and closed issues
        open_issues = self.get_repository_issues(owner, repo, state='open', per_page=100)
        closed_issues = self.get_repository_issues(owner, repo, state='closed', per_page=100)
        
        metrics = {
            'repository': f'{owner}/{repo}',
            'open_issues': len(open_issues),
            'closed_issues_sample': len(closed_issues),
            'labels': Counter(),
            'top_authors': Counter(),
            'issues_with_no_comments': 0,
            'average_comments': 0,
            'old_issues': [],
            'recently_updated': []
        }
        
        total_comments = 0
        
        for issue in open_issues:
            # Count labels
            for label in issue.get('labels', []):
                metrics['labels'][label['name']] += 1
            
            # Count authors
            author = issue['user']['login']
            metrics['top_authors'][author] += 1
            
            # Track comments
            comment_count = issue.get('comments', 0)
            total_comments += comment_count
            
            if comment_count == 0:
                metrics['issues_with_no_comments'] += 1
            
            # Find old issues
            created = datetime.strptime(issue['created_at'], '%Y-%m-%dT%H:%M:%SZ')
            days_old = (datetime.utcnow() - created).days
            
            if days_old > 180:  # 6 months
                metrics['old_issues'].append({
                    'number': issue['number'],
                    'title': issue['title'],
                    'days_old': days_old,
                    'url': issue['html_url']
                })
            
            # Recently updated
            updated = datetime.strptime(issue['updated_at'], '%Y-%m-%dT%H:%M:%SZ')
            if (datetime.utcnow() - updated).days < 7:
                metrics['recently_updated'].append({
                    'number': issue['number'],
                    'title': issue['title']
                })
        
        if open_issues:
            metrics['average_comments'] = total_comments / len(open_issues)
        
        metrics['top_labels'] = dict(metrics['labels'].most_common(10))
        metrics['top_authors'] = dict(metrics['top_authors'].most_common(10))
        metrics['old_issues'] = sorted(metrics['old_issues'], key=lambda x: x['days_old'], reverse=True)[:10]
        
        del metrics['labels']  # Remove Counter object
        
        return metrics
    
    def analyze_pr_metrics(self, owner, repo):
        """Analyze pull request metrics."""
        open_prs = self.get_pull_requests(owner, repo, state='open', per_page=100)
        closed_prs = self.get_pull_requests(owner, repo, state='closed', per_page=100)
        
        metrics = {
            'repository': f'{owner}/{repo}',
            'open_prs': len(open_prs),
            'closed_prs_sample': len(closed_prs),
            'draft_prs': 0,
            'prs_by_author': Counter(),
            'stale_prs': [],
            'recently_merged': []
        }
        
        for pr in open_prs:
            # Count drafts
            if pr.get('draft', False):
                metrics['draft_prs'] += 1
            
            # Track authors
            author = pr['user']['login']
            metrics['prs_by_author'][author] += 1
            
            # Find stale PRs
            created = datetime.strptime(pr['created_at'], '%Y-%m-%dT%H:%M:%SZ')
            days_old = (datetime.utcnow() - created).days
            
            if days_old > 30:
                metrics['stale_prs'].append({
                    'number': pr['number'],
                    'title': pr['title'],
                    'days_old': days_old,
                    'author': author
                })
        
        # Recently merged PRs
        for pr in closed_prs:
            if pr.get('merged_at'):
                merged = datetime.strptime(pr['merged_at'], '%Y-%m-%dT%H:%M:%SZ')
                if (datetime.utcnow() - merged).days < 7:
                    metrics['recently_merged'].append({
                        'number': pr['number'],
                        'title': pr['title'],
                        'author': pr['user']['login']
                    })
        
        metrics['top_contributors'] = dict(metrics['prs_by_author'].most_common(10))
        metrics['stale_prs'] = sorted(metrics['stale_prs'], key=lambda x: x['days_old'], reverse=True)[:10]
        
        del metrics['prs_by_author']
        
        return metrics
    
    def find_good_first_issues(self, owner, repo):
        """Find issues labeled as 'good first issue' or similar."""
        labels = ['good first issue', 'good-first-issue', 'beginner', 'easy', 'starter']
        
        all_issues = []
        for label in labels:
            issues = self.get_repository_issues(owner, repo, state='open', labels=label)
            all_issues.extend(issues)
        
        # Remove duplicates
        unique_issues = {issue['id']: issue for issue in all_issues}
        
        return list(unique_issues.values())
    
    def save_to_json(self, data, filename):
        """Save data to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")


def main():
    """Example usage of the issues scraper."""
    scraper = GitHubIssuesScraper()
    
    # Get repository issues
    print("--- Repository Issues ---")
    issues = scraper.get_repository_issues('microsoft', 'vscode', state='open', per_page=5)
    print(f"Found {len(issues)} open issues")
    for issue in issues[:3]:
        print(f"#{issue['number']}: {issue['title']}")
        print(f"  Labels: {[label['name'] for label in issue.get('labels', [])]}")
    
    # Get pull requests
    print("\n--- Pull Requests ---")
    prs = scraper.get_pull_requests('facebook', 'react', state='open', per_page=5)
    print(f"Found {len(prs)} open pull requests")
    for pr in prs[:3]:
        print(f"#{pr['number']}: {pr['title']}")
        print(f"  Author: {pr['user']['login']}")
    
    # Search for issues
    print("\n--- Searching Issues ---")
    search_results = scraper.search_issues(
        'is:issue is:open label:bug repo:django/django',
        per_page=5
    )
    if search_results:
        print(f"Total found: {search_results.get('total_count', 0)}")
        for item in search_results['items'][:3]:
            print(f"- {item['title']} (#{item['number']})")
    
    # Analyze issue metrics
    print("\n--- Issue Metrics Analysis ---")
    metrics = scraper.analyze_issue_metrics('nodejs', 'node')
    print(f"Open issues: {metrics['open_issues']}")
    print(f"Issues with no comments: {metrics['issues_with_no_comments']}")
    print(f"Average comments per issue: {metrics['average_comments']:.2f}")
    print(f"Top labels: {list(metrics['top_labels'].keys())[:5]}")
    
    # Analyze PR metrics
    print("\n--- Pull Request Metrics ---")
    pr_metrics = scraper.analyze_pr_metrics('nodejs', 'node')
    print(f"Open PRs: {pr_metrics['open_prs']}")
    print(f"Draft PRs: {pr_metrics['draft_prs']}")
    print(f"Stale PRs (>30 days): {len(pr_metrics['stale_prs'])}")
    
    # Find good first issues
    print("\n--- Good First Issues ---")
    good_issues = scraper.find_good_first_issues('microsoft', 'vscode')
    print(f"Found {len(good_issues)} beginner-friendly issues")
    for issue in good_issues[:3]:
        print(f"- #{issue['number']}: {issue['title']}")
    
    # Save metrics
    scraper.save_to_json(metrics, 'issue_metrics.json')


if __name__ == '__main__':
    main()
