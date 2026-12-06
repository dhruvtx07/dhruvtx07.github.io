#!/usr/bin/env python3
"""
Manual script to fetch and update API data for the portfolio
"""
import requests
import json
import datetime
import time
import os
import re

def fetch_with_retry(url, max_retries=3, base_delay=5, timeout=30):
    """Fetch data with retry logic for rate limiting"""
    for attempt in range(max_retries):
        try:
            print(f'  Attempt {attempt + 1}/{max_retries} for {url}')
            response = requests.get(url, timeout=timeout)
            
            if response.status_code == 200:
                return response.json(), response.status_code, response.headers
            elif response.status_code == 429:
                # Rate limited - wait and retry
                wait_time = base_delay * (2 ** attempt)  # Exponential backoff
                print(f'  Rate limited (429). Waiting {wait_time} seconds before retry...')
                if attempt < max_retries - 1:
                    time.sleep(wait_time)
                    continue
                else:
                    print(f'  Max retries reached for {url}')
                    return None, response.status_code, None
            else:
                print(f'  Failed with status {response.status_code} from {url}')
                return None, response.status_code, None
        except Exception as e:
            print(f'  Error with endpoint {url}: {str(e)}')
            if attempt < max_retries - 1:
                time.sleep(base_delay * (2 ** attempt))
            continue
    return None, None, None

def update_github_data():
    """Update GitHub profile data"""
    print('\n=== Updating GitHub Profile Data ===')
    username = 'dhruvtx07'
    api_url = f'https://api.github.com/users/{username}'
    
    try:
        time.sleep(1)
        print(f'Fetching GitHub profile data for: {username}')
        user_data, status, _ = fetch_with_retry(api_url, base_delay=2)
        
        if user_data:
            print(f'User data keys: {list(user_data.keys())}')
            
            # Get repositories
            time.sleep(1)
            print('Fetching repositories...')
            repos_data, repos_status, _ = fetch_with_retry(f'{api_url}/repos?per_page=100&sort=updated', base_delay=2)
            if repos_data:
                user_data['repositories'] = repos_data
                print(f'Found {len(user_data["repositories"])} repositories')
            else:
                print(f'Failed to fetch repositories: {repos_status}')
            
            # Get followers
            time.sleep(1)
            print('Fetching followers...')
            followers_data, followers_status, _ = fetch_with_retry(f'{api_url}/followers?per_page=100', base_delay=2)
            if followers_data:
                user_data['followers_list'] = followers_data
                print(f'Found {len(user_data["followers_list"])} followers')
            else:
                print(f'Failed to fetch followers: {followers_status}')
            
            # Create final data structure
            final_data = {
                'lastUpdated': datetime.datetime.now().isoformat(),
                'data': user_data
            }
            
            # Write to file
            os.makedirs('data', exist_ok=True)
            with open('data/github-profile.json', 'w') as f:
                json.dump(final_data, f, indent=2)
            
            print('[SUCCESS] GitHub profile data updated successfully')
            return True
        else:
            print(f'[FAILED] Failed to fetch GitHub data: {status}')
            return False
    except Exception as e:
        print(f'[ERROR] Error fetching GitHub data: {str(e)}')
        return False

def update_github_heatmap():
    """Build a local dark-theme SVG from GitHub's public contribution grid.

    GitHub's public /users/<username>/contributions endpoint is the same
    source used by the profile contribution graph. The browser cannot safely
    fetch and restyle this cross-origin markup, so the scheduled updater
    retrieves it server-side and writes a same-origin SVG for the portfolio.
    """
    print('\n=== Updating GitHub Contribution Heatmap ===')
    username = 'dhruvtx07'
    api_url = f'https://github.com/users/{username}/contributions'
    headers = {
        'User-Agent': 'portfolio-data-updater',
        'X-Requested-With': 'XMLHttpRequest',
    }

    try:
        response = requests.get(api_url, headers=headers, timeout=30)
        if response.status_code == 200:
            tooltip_counts = {}
            for tooltip in re.finditer(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>(.*?)</tool-tip>', response.text, re.S):
                tooltip_text = re.sub(r'<[^>]+>', '', tooltip.group(2)).strip()
                count_match = re.search(r'([\d,]+)\s+contributions?\s+on', tooltip_text, re.I)
                tooltip_counts[tooltip.group(1)] = int(count_match.group(1).replace(',', '')) if count_match else 0

            days = []
            for cell in re.findall(r'<td\b[^>]*>', response.text):
                if 'ContributionCalendar-day' not in cell:
                    continue
                date_match = re.search(r'\bdata-date="([0-9]{4}-[0-9]{2}-[0-9]{2})"', cell)
                level_match = re.search(r'\bdata-level="([0-4])"', cell)
                if date_match and level_match:
                    id_match = re.search(r'\bid="([^"]+)"', cell)
                    count = tooltip_counts.get(id_match.group(1), 0) if id_match else 0
                    days.append((datetime.date.fromisoformat(date_match.group(1)), int(level_match.group(1)), count))

            if not days:
                print('[FAILED] GitHub contribution grid could not be parsed')
                return False

            days.sort(key=lambda entry: entry[0])
            start_date, end_date = days[0][0], days[-1][0]
            cell_size, gap, label_width = 11, 3, 30
            weeks = ((end_date - start_date).days // 7) + 1
            svg_width = label_width + weeks * (cell_size + gap)
            svg_height = 24 + 7 * (cell_size + gap)
            colors = ['#161b22', '#0e4429', '#006d32', '#26a641', '#39d353']
            month_labels = []
            previous_month = None

            cells = []
            for date, level, count in days:
                week = (date - start_date).days // 7
                weekday = (date.weekday() + 1) % 7  # Sunday starts each column.
                x = label_width + week * (cell_size + gap)
                y = 20 + weekday * (cell_size + gap)
                if date.month != previous_month and date.day <= 7:
                    month_labels.append((x, date.strftime('%b')))
                    previous_month = date.month
                cells.append(
                    f'<rect x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" '
                    f'rx="2" fill="{colors[level]}" data-date="{date.isoformat()}" '
                    f'data-level="{level}" data-count="{count}"></rect>'
                )

            labels = ''.join(
                f'<text x="{x}" y="11" font-size="9" fill="#8b949e">{month}</text>'
                for x, month in month_labels
            )
            day_labels = (
                '<text x="0" y="38" font-size="9" fill="#8b949e">Mon</text>'
                '<text x="0" y="66" font-size="9" fill="#8b949e">Wed</text>'
                '<text x="0" y="94" font-size="9" fill="#8b949e">Fri</text>'
            )
            svg_text = (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{svg_width}" height="{svg_height}" '
                f'viewBox="0 0 {svg_width} {svg_height}" role="img" '
                f'aria-label="GitHub contributions from {start_date.isoformat()} to {end_date.isoformat()}">'
                f'{labels}{day_labels}{"".join(cells)}</svg>'
            )

            os.makedirs('data', exist_ok=True)
            with open('data/github-heatmap.svg', 'w', encoding='utf-8') as f:
                f.write(svg_text)

            print(f'[SUCCESS] GitHub heatmap updated successfully ({len(days)} days, {start_date} to {end_date})')
            return True
        else:
            print(f'[FAILED] Failed to fetch GitHub heatmap: {response.status_code}')
            return False
    except Exception as e:
        print(f'[ERROR] Error fetching GitHub heatmap: {str(e)}')
        return False

LEETCODE_USERNAME = 'dhruvtx07'
LEETCODE_GRAPHQL_URL = 'https://leetcode.com/graphql'

def leetcode_graphql(query, variables=None, max_retries=3):
    """Query LeetCode's own public GraphQL API directly - the same endpoint
    leetcode.com's own frontend uses to render profile pages.

    This replaces a set of third-party mirror APIs (alfa-leetcode-api on
    Render's free tier, leetcode-stats-api on Heroku/Render, etc.) that were
    the actual source of "unreliable" data: free-tier hosts sleep and take
    30-60s to cold-start, occasionally time out entirely, and return
    inconsistently-shaped JSON across mirrors. Querying LeetCode directly
    needs no auth and removes that middleman.
    """
    headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36',
        'Referer': f'https://leetcode.com/{LEETCODE_USERNAME}/',
    }
    payload = {'query': query, 'variables': variables or {}}

    for attempt in range(max_retries):
        try:
            response = requests.post(LEETCODE_GRAPHQL_URL, json=payload, headers=headers, timeout=30)
            if response.status_code == 200:
                body = response.json()
                if 'errors' in body:
                    print(f'  GraphQL errors: {body["errors"]}')
                    return None
                return body.get('data')
            elif response.status_code == 429:
                wait_time = 5 * (2 ** attempt)
                print(f'  Rate limited (429). Waiting {wait_time}s before retry...')
                if attempt < max_retries - 1:
                    time.sleep(wait_time)
                    continue
                return None
            else:
                print(f'  Failed with status {response.status_code}')
                return None
        except Exception as e:
            print(f'  Error querying LeetCode GraphQL: {str(e)}')
            if attempt < max_retries - 1:
                time.sleep(5 * (2 ** attempt))
            continue
    return None

def update_leetcode_data():
    """Fetch profile stats, contest ranking, badges, and the submission
    calendar in a single request and write one consolidated file.

    Replaces the old 4-file setup (leetcode-calendar.json, -contest.json,
    -history.json, -stats.json), each independently fetched from a
    different unreliable third-party mirror with its own response shape -
    which is also why main.js used to carry so much defensive "which API
    format is this" branching.
    """
    print('\n=== Updating LeetCode Data ===')

    query = """
    query userProfile($username: String!) {
      matchedUser(username: $username) {
        username
        profile { ranking }
        submitStats { acSubmissionNum { difficulty count } }
        userCalendar { submissionCalendar }
        badges { displayName }
      }
      userContestRanking(username: $username) {
        attendedContestsCount
        rating
        globalRanking
        topPercentage
        badge { name }
      }
      allQuestionsCount { difficulty count }
    }
    """

    data = leetcode_graphql(query, {'username': LEETCODE_USERNAME})

    if not data or not data.get('matchedUser'):
        print(f'[FAILED] LeetCode user "{LEETCODE_USERNAME}" not found or API unreachable')
        return False

    matched_user = data['matchedUser']
    contest = data.get('userContestRanking') or {}
    totals = {q['difficulty']: q['count'] for q in data.get('allQuestionsCount', [])}
    solved = {s['difficulty']: s['count'] for s in matched_user['submitStats']['acSubmissionNum']}

    def pct(solved_count, total_count):
        return round((solved_count / total_count) * 100, 1) if total_count else 0

    easy_solved = solved.get('Easy', 0)
    medium_solved = solved.get('Medium', 0)
    hard_solved = solved.get('Hard', 0)

    final_data = {
        'lastUpdated': datetime.datetime.now().isoformat(),
        'username': LEETCODE_USERNAME,
        'ranking': matched_user['profile']['ranking'],
        'totalSolved': solved.get('All', 0),
        'totalQuestions': totals.get('All', 0),
        'easySolved': easy_solved,
        'easyTotal': totals.get('Easy', 0),
        'easyPercentage': pct(easy_solved, totals.get('Easy', 0)),
        'mediumSolved': medium_solved,
        'mediumTotal': totals.get('Medium', 0),
        'mediumPercentage': pct(medium_solved, totals.get('Medium', 0)),
        'hardSolved': hard_solved,
        'hardTotal': totals.get('Hard', 0),
        'hardPercentage': pct(hard_solved, totals.get('Hard', 0)),
        'contest': {
            'attendedContestsCount': contest.get('attendedContestsCount'),
            'rating': round(contest['rating']) if contest.get('rating') is not None else None,
            'globalRanking': contest.get('globalRanking'),
            'topPercentage': contest.get('topPercentage'),
            'badge': (contest.get('badge') or {}).get('name'),
        },
        'badges': [b['displayName'] for b in matched_user.get('badges', [])],
        'submissionCalendar': json.loads(matched_user['userCalendar']['submissionCalendar'] or '{}'),
        'apiSource': LEETCODE_GRAPHQL_URL,
    }

    os.makedirs('data', exist_ok=True)
    with open('data/leetcode-profile.json', 'w') as f:
        json.dump(final_data, f, indent=2)

    print('[SUCCESS] LeetCode data updated successfully')
    return True

# Repos that are not real showcase projects (the special GitHub
# profile-README repo, this Portfolio site's own source, and daily-problem
# trackers) and should never render as a Project card no matter what's on
# GitHub. Edit this set any time without touching GitHub itself - it's a
# purely local, git-tracked lever.
PROJECT_EXCLUDED_REPOS = {
    'dhruvtx07',   # special GitHub profile README repo
    'Portfolio',      # this site's own source
    'dhruvtx07.github.io',  # this site's deployed-source repository
    'portfolio_backend',    # portfolio plumbing, not a showcase project
    'preply_backend',       # linked from the PrepLy featured project card
    'quiz_platform',        # internal project component, surfaced through AssessLy
    'DSA_java',             # practice repository, not a portfolio showcase project
    'CS-208',         # coursework
    'LEETCODE',       # solutions dump - already surfaced via the Profiles section
    'GFG-POTD',       # daily-problem tracker
}

def load_project_overrides():
    """Manually curated copy for specific repos (description, tech tags,
    extra links, icon/logo). A repo with no entry here still shows up
    automatically - just with GitHub's raw description and primary language
    as its only tag, until someone polishes it here."""
    try:
        with open('data/project-overrides.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def update_projects_data():
    """Auto-generate the Projects list from the user's live GitHub repos,
    merged with manual overrides for polished copy on specific repos.

    Because the output is rebuilt from scratch from the current GitHub repo
    list every run, a repo that's deleted or renamed on GitHub simply isn't
    in that list anymore and drops out of projects.json (and therefore off
    the site) on the next scheduled run - no separate cleanup step needed.
    """
    print('\n=== Updating Projects Data ===')
    username = 'dhruvtx07'
    overrides = load_project_overrides()

    repos_data, status, _ = fetch_with_retry(
        f'https://api.github.com/users/{username}/repos?per_page=100&sort=pushed', base_delay=2
    )
    if not repos_data:
        print(f'[FAILED] Failed to fetch repos: {status}')
        return False

    projects = []
    for repo in repos_data:
        name = repo['name']
        if repo.get('fork') or repo.get('archived') or name in PROJECT_EXCLUDED_REPOS:
            continue

        override = overrides.get(name, {})
        projects.append({
            'name': name,
            'displayName': override.get('displayName') or name.replace('-', ' ').replace('_', ' '),
            'description': override.get('description') or repo.get('description') or 'No description yet.',
            'tech': override.get('tech') or ([repo['language']] if repo.get('language') else []),
            'githubUrl': repo['html_url'],
            'githubLabel': override.get('githubLabel', 'Code'),
            'extraLinks': override.get('extraLinks', []),
            'image': override.get('image'),
            'logo': override.get('logo'),
            'icon': override.get('icon'),
            'stars': repo.get('stargazers_count', 0),
            'language': repo.get('language'),
            'updatedAt': repo.get('pushed_at'),
            'curated': name in overrides,
        })

    # Curated (manually polished) projects first, in the override file's
    # key order; everything else follows, most-recently-pushed first.
    curated_order = list(overrides.keys())
    curated = sorted(
        [p for p in projects if p['curated']],
        key=lambda p: curated_order.index(p['name'])
    )
    rest = sorted(
        [p for p in projects if not p['curated']],
        key=lambda p: p['updatedAt'] or '',
        reverse=True
    )

    final_data = {
        'lastUpdated': datetime.datetime.now().isoformat(),
        'projects': curated + rest,
    }

    os.makedirs('data', exist_ok=True)
    with open('data/projects.json', 'w') as f:
        json.dump(final_data, f, indent=2)

    print(f'[SUCCESS] Projects data updated successfully ({len(final_data["projects"])} projects, {len(curated)} curated)')
    return True

def main():
    """Main function to update all data"""
    print('=' * 50)
    print('Portfolio Data Update Script')
    print('=' * 50)
    
    results = {
        'GitHub': update_github_data(),
        'GitHub Heatmap': update_github_heatmap(),
        'Projects': update_projects_data(),
        'LeetCode': update_leetcode_data(),
    }
    
    print('\n' + '=' * 50)
    print('Update Summary:')
    print('=' * 50)
    for service, success in results.items():
        status = '[SUCCESS]' if success else '[FAILED]'
        print(f'{service}: {status}')
    
    successful = sum(results.values())
    total = len(results)
    print(f'\nTotal: {successful}/{total} updates successful')
    print('=' * 50)

if __name__ == '__main__':
    main()

