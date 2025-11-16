# GitHub Scrapers Collection 🚀

A comprehensive collection of 10 different GitHub scrapers, each using different techniques and APIs to extract data from GitHub. From official APIs to web scraping, this repository demonstrates various approaches to GitHub data collection.

## 📋 Table of Contents

- [Overview](#overview)
- [Installation](#installation)
- [The 10 Scrapers](#the-10-scrapers)
- [Usage Examples](#usage-examples)
- [Rate Limits](#rate-limits)
- [Best Practices](#best-practices)
- [Legal & Ethics](#legal--ethics)

## 🎯 Overview

This project contains 10 different GitHub scrapers, each with unique capabilities:

| #   | Scraper       | Technique               | Best For                   |
| --- | ------------- | ----------------------- | -------------------------- |
| 1   | REST API      | Official REST API v3    | General purpose, reliable  |
| 2   | GraphQL API   | Official GraphQL API v4 | Efficient complex queries  |
| 3   | BeautifulSoup | HTML parsing            | Simple web scraping        |
| 4   | Selenium      | Browser automation      | Dynamic JavaScript content |
| 5   | RSS Feeds     | Atom/RSS feeds          | Activity monitoring        |
| 6   | Trending      | Web scraping            | Discovering popular repos  |
| 7   | User Activity | Events API              | Tracking contributions     |
| 8   | Code Search   | Search API              | Finding code snippets      |
| 9   | Issues/PRs    | Issues API              | Project management         |
| 10  | Async         | Concurrent requests     | High-performance scraping  |

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- GitHub Personal Access Token (recommended)

### Setup

1. **Clone or download this repository**

2. **Create a virtual environment** (recommended):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. **Install dependencies**:

```powershell
pip install -r requirements.txt
```

4. **Configure GitHub Token** (optional but recommended):
   - Go to GitHub Settings → Developer settings → Personal access tokens
   - Generate a new token with appropriate permissions
   - Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
   - Edit `.env` and add your token:
   ```
   GITHUB_TOKEN=your_token_here
   ```

## 🔧 The 10 Scrapers

### 1️⃣ REST API Scraper (`1_rest_api_scraper.py`)

**How it works:** Uses GitHub's official REST API v3 to fetch structured JSON data.

**Features:**

- ✅ Most reliable and recommended approach
- ✅ Authenticated requests for higher rate limits
- ✅ Built-in pagination support
- ✅ Rate limit information

**Use cases:**

- Fetching repository details (stars, forks, description)
- Getting user information
- Searching repositories
- Listing contributors

**Example:**

```python
from 1_rest_api_scraper import GitHubRESTScraper

scraper = GitHubRESTScraper()
repo = scraper.get_repository('microsoft', 'vscode')
print(f"Stars: {repo['stargazers_count']}")
```

**Rate limits:**

- Authenticated: 5,000 requests/hour
- Unauthenticated: 60 requests/hour

---

### 2️⃣ GraphQL API Scraper (`2_graphql_api_scraper.py`)

**How it works:** Uses GitHub's GraphQL API v4 to fetch exactly the data you need in a single request.

**Features:**

- ✅ Fetch multiple resources in one request
- ✅ Get only the fields you need (no over-fetching)
- ✅ More efficient than REST for complex queries
- ✅ Supports nested data structures

**Use cases:**

- Complex queries with multiple related resources
- Fetching specific fields to reduce bandwidth
- Building dashboards with diverse data
- Analyzing relationships (repos, users, commits)

**Example:**

```python
from 2_graphql_api_scraper import GitHubGraphQLScraper

scraper = GitHubGraphQLScraper()
data = scraper.get_repository_details('facebook', 'react')
# Returns repo info + issues + PRs + languages in one request
```

**Rate limits:**

- 5,000 points per hour (queries cost different amounts)

---

### 3️⃣ BeautifulSoup Web Scraper (`3_beautifulsoup_scraper.py`)

**How it works:** Parses GitHub's HTML pages directly using BeautifulSoup.

**Features:**

- ✅ No API token required
- ✅ Can access data not available via API
- ⚠️ Subject to breaking if HTML structure changes
- ⚠️ Slower than API methods

**Use cases:**

- When you don't have an API token
- Educational purposes
- Scraping specific UI elements
- Backup method when API is unavailable

**Example:**

```python
from 3_beautifulsoup_scraper import GitHubBeautifulSoupScraper

scraper = GitHubBeautifulSoupScraper()
repo_data = scraper.scrape_repository('django', 'django')
print(repo_data['topics'])  # Extract topics/tags
```

**Limitations:**

- No official rate limits but should be respectful
- Can break if GitHub changes HTML structure

---

### 4️⃣ Selenium Browser Scraper (`4_selenium_scraper.py`)

**How it works:** Automates a real web browser (Chrome) to scrape JavaScript-rendered content.

**Features:**

- ✅ Handles dynamic JavaScript content
- ✅ Can interact with page elements
- ✅ Take screenshots
- ✅ Simulate user behavior
- ⚠️ Slower than other methods
- ⚠️ Requires ChromeDriver

**Use cases:**

- Scraping trending page (dynamic content)
- Content loaded via AJAX/JavaScript
- Testing scraping strategies
- Taking screenshots of profiles/repos

**Example:**

```python
from 4_selenium_scraper import GitHubSeleniumScraper

scraper = GitHubSeleniumScraper(headless=True)
trending = scraper.scrape_trending_page(language='python', since='daily')
scraper.close()
```

**Setup:**

- Automatically downloads ChromeDriver using webdriver-manager
- Can run in headless mode (no visible browser)

---

### 5️⃣ RSS Feed Scraper (`5_rss_feed_scraper.py`)

**How it works:** Parses GitHub's Atom/RSS feeds for activity tracking.

**Features:**

- ✅ No authentication required
- ✅ No rate limits
- ✅ Real-time activity updates
- ✅ Simple XML/Atom format

**Use cases:**

- Monitoring user activity
- Tracking repository commits
- Following repository releases
- Building activity dashboards

**Example:**

```python
from 5_rss_feed_scraper import GitHubRSSFeedScraper

scraper = GitHubRSSFeedScraper()
activities = scraper.get_user_activity('torvalds')
releases = scraper.get_repository_releases('nodejs', 'node')
```

**Available feeds:**

- User activity: `github.com/{username}.atom`
- Repository commits: `github.com/{owner}/{repo}/commits.atom`
- Releases: `github.com/{owner}/{repo}/releases.atom`
- Tags: `github.com/{owner}/{repo}/tags.atom`

---

### 6️⃣ Trending Repositories Scraper (`6_trending_scraper.py`)

**How it works:** Scrapes GitHub's trending page to discover popular repositories.

**Features:**

- ✅ Find daily, weekly, monthly trending repos
- ✅ Filter by programming language
- ✅ Track trending developers
- ✅ Multi-language support

**Use cases:**

- Discovering popular new projects
- Tracking technology trends
- Building trending dashboards
- Market research

**Example:**

```python
from 6_trending_scraper import GitHubTrendingScraper

scraper = GitHubTrendingScraper()
# Get daily trending Python repos
trending = scraper.get_trending(language='python', since='daily')
# Get trending developers
devs = scraper.get_trending_developers(language='javascript')
```

**Time ranges:**

- `daily`: Today's trending
- `weekly`: This week's trending
- `monthly`: This month's trending

---

### 7️⃣ User Activity Scraper (`7_user_activity_scraper.py`)

**How it works:** Uses the Events API to track user actions and contributions.

**Features:**

- ✅ Monitor developer activity
- ✅ Track various event types (push, PR, issues)
- ✅ Analyze contribution patterns
- ✅ Compare multiple users

**Use cases:**

- Building activity dashboards
- Tracking team contributions
- Analyzing collaboration patterns
- Monitoring specific developers

**Example:**

```python
from 7_user_activity_scraper import GitHubActivityScraper

scraper = GitHubActivityScraper()
analysis = scraper.analyze_user_activity('gvanrossum')
print(analysis['event_types'])  # PushEvent, CreateEvent, etc.
```

**Event types tracked:**

- PushEvent (code pushes)
- CreateEvent (branch/tag creation)
- IssuesEvent (issue activity)
- PullRequestEvent (PR activity)
- WatchEvent (starring repos)
- ForkEvent (forking repos)

---

### 8️⃣ Code Search Scraper (`8_code_search_scraper.py`)

**How it works:** Uses GitHub's Code Search API to find code snippets across repositories.

**Features:**

- ✅ Search by language, filename, extension
- ✅ Search in specific repos or users
- ✅ Use qualifiers (size, stars, forks)
- ✅ Find implementation examples

**Use cases:**

- Finding code examples
- Security audits (finding vulnerabilities)
- License compliance checks
- API usage analysis

**Example:**

```python
from 8_code_search_scraper import GitHubCodeSearchScraper

scraper = GitHubCodeSearchScraper()
# Find asyncio usage in Python
results = scraper.search_by_import_statement('import asyncio', 'python')
# Search for vulnerable patterns
vulns = scraper.find_vulnerable_code('eval(input', 'python')
```

**Search qualifiers:**

- `language:python` - Filter by language
- `extension:js` - Filter by file extension
- `filename:config` - Specific filename
- `repo:owner/name` - Search in specific repo
- `size:>1000` - File size filters

---

### 9️⃣ Issues & Pull Requests Scraper (`9_issues_scraper.py`)

**How it works:** Uses the Issues API to track bugs, features, and pull requests.

**Features:**

- ✅ Search issues by state, labels, assignees
- ✅ Track PR status and reviews
- ✅ Analyze issue/PR metrics
- ✅ Find beginner-friendly issues

**Use cases:**

- Project management dashboards
- Bug tracking analysis
- Community engagement metrics
- Release planning

**Example:**

```python
from 9_issues_scraper import GitHubIssuesScraper

scraper = GitHubIssuesScraper()
# Get issue metrics
metrics = scraper.analyze_issue_metrics('nodejs', 'node')
# Find good first issues
beginner_issues = scraper.find_good_first_issues('microsoft', 'vscode')
```

**Metrics analyzed:**

- Open/closed issue counts
- Label distribution
- Top contributors
- Stale issues
- Response times

---

### 🔟 Async High-Performance Scraper (`10_async_scraper.py`)

**How it works:** Uses asyncio and aiohttp for concurrent API requests.

**Features:**

- ✅ 10-100x faster than synchronous scraping
- ✅ Concurrent API requests
- ✅ Rate limit handling
- ✅ Progress tracking
- ✅ Batch operations

**Use cases:**

- Bulk repository analysis
- Large-scale data collection
- Batch user/organization scraping
- Performance-critical applications

**Example:**

```python
import asyncio
from 10_async_scraper import GitHubAsyncScraper

async def main():
    async with GitHubAsyncScraper(max_concurrent=10) as scraper:
        # Fetch 100 repos concurrently
        repos = [('owner', 'repo'), ...]
        results = await scraper.get_repositories_bulk(repos)

asyncio.run(main())
```

**Performance:**

- Fetches 10+ resources simultaneously
- Handles rate limiting automatically
- 10-100x faster than sequential requests

---

## 📚 Usage Examples

### Quick Start Examples

**1. Get repository stars:**

```powershell
python 1_rest_api_scraper.py
```

**2. Find trending Python repos:**

```powershell
python 6_trending_scraper.py
```

**3. Analyze user activity:**

```powershell
python 7_user_activity_scraper.py
```

**4. Search for code:**

```powershell
python 8_code_search_scraper.py
```

### Custom Usage

Each scraper can be imported and used in your own scripts:

```python
# Import any scraper
from 1_rest_api_scraper import GitHubRESTScraper
from 10_async_scraper import GitHubAsyncScraper
import asyncio

# Use REST API synchronously
scraper = GitHubRESTScraper()
repo = scraper.get_repository('python', 'cpython')

# Use async for bulk operations
async def bulk_scrape():
    async with GitHubAsyncScraper() as scraper:
        repos = await scraper.get_repositories_bulk([
            ('microsoft', 'vscode'),
            ('facebook', 'react'),
            ('nodejs', 'node')
        ])
        return repos

results = asyncio.run(bulk_scrape())
```

## ⚡ Rate Limits

Understanding GitHub's rate limits is crucial:

| Method       | Authenticated     | Unauthenticated   |
| ------------ | ----------------- | ----------------- |
| REST API     | 5,000/hour        | 60/hour           |
| GraphQL API  | 5,000 points/hour | Not available     |
| Search API   | 30/minute         | 10/minute         |
| Web Scraping | No official limit | No official limit |
| RSS Feeds    | No limit          | No limit          |

**Tips:**

- Always use authentication when possible
- Implement rate limit checking
- Use async scraper for bulk operations
- Cache results when appropriate
- Respect GitHub's terms of service

## 🎯 Best Practices

### 1. **Choose the Right Tool**

- **Need reliability?** → Use REST or GraphQL API
- **Need speed?** → Use Async scraper
- **No token?** → Use RSS feeds or web scraping
- **Complex queries?** → Use GraphQL
- **Simple tasks?** → Use REST API

### 2. **Handle Rate Limits**

```python
# Check rate limit before scraping
scraper = GitHubRESTScraper()
rate_limit = scraper.get_rate_limit()
if rate_limit['rate']['remaining'] < 100:
    print("Rate limit low, waiting...")
```

### 3. **Use Caching**

```python
import json
from pathlib import Path

# Cache results
def get_cached_or_fetch(key, fetch_func):
    cache_file = Path(f'cache/{key}.json')
    if cache_file.exists():
        return json.loads(cache_file.read_text())

    data = fetch_func()
    cache_file.parent.mkdir(exist_ok=True)
    cache_file.write_text(json.dumps(data))
    return data
```

### 4. **Error Handling**

```python
try:
    data = scraper.get_repository('owner', 'repo')
except Exception as e:
    print(f"Error: {e}")
    # Fallback or retry logic
```

### 5. **Respect GitHub's Terms**

- Don't hammer the servers
- Add delays between requests
- Use authenticated requests
- Follow robots.txt
- Cache when possible

## ⚖️ Legal & Ethics

### Legal Considerations

- ✅ GitHub's API is public and free to use
- ✅ Web scraping public data is generally legal
- ⚠️ Review GitHub's [Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service)
- ⚠️ Don't scrape private repositories without permission
- ⚠️ Respect rate limits and robots.txt

### Ethical Guidelines

1. **Be Respectful:** Don't overload GitHub's servers
2. **Attribute Data:** Credit GitHub when using their data
3. **Privacy:** Don't scrape personal information
4. **Purpose:** Use data for legitimate purposes
5. **Transparency:** Be clear about how you collect data

### robots.txt

Check GitHub's robots.txt: https://github.com/robots.txt

## 🤝 Contributing

Feel free to:

- Report bugs
- Suggest new scraper types
- Improve existing scrapers
- Add more examples

## 📄 License

This project is for educational purposes. Make sure to:

- Comply with GitHub's Terms of Service
- Use responsibly
- Add appropriate attribution
- Respect rate limits

## 🔗 Resources

- [GitHub REST API Docs](https://docs.github.com/en/rest)
- [GitHub GraphQL API Docs](https://docs.github.com/en/graphql)
- [GitHub Search Syntax](https://docs.github.com/en/search-github/searching-on-github)
- [Rate Limit Documentation](https://docs.github.com/en/rest/rate-limit)

## 📞 Support

If you encounter issues:

1. Check that dependencies are installed
2. Verify your GitHub token is valid
3. Check rate limits
4. Review error messages
5. Consult GitHub's API documentation

---

**Happy Scraping! 🚀**

_Remember: With great power comes great responsibility. Use these tools ethically and responsibly._
