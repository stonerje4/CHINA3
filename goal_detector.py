#!/usr/bin/env python3
"""
Premier League Goal Detector
============================
Polls ESPN for live PL matches, detects goals, searches Reddit for clips.
"""

import json
import re
import time
import requests
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, List, Dict, Tuple

# State file
STATE_FILE = Path(__file__).parent / "match_state.json"

# ESPN API
ESPN_PL_URL = "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard"

# Team name variations for Reddit search
TEAM_ALIASES = {
    "Manchester United": ["Man United", "Man Utd", "Manchester United", "MUFC"],
    "Manchester City": ["Man City", "Manchester City", "MCFC", "City"],
    "Tottenham Hotspur": ["Tottenham", "Spurs", "Tottenham Hotspur"],
    "Arsenal": ["Arsenal", "Gunners"],
    "Chelsea": ["Chelsea", "Blues"],
    "Liverpool": ["Liverpool", "LFC"],
    "Newcastle United": ["Newcastle", "Newcastle United", "NUFC"],
    "Aston Villa": ["Aston Villa", "Villa"],
    "Brighton & Hove Albion": ["Brighton", "Brighton & Hove"],
    "West Ham United": ["West Ham", "West Ham United", "Hammers"],
    "Wolverhampton Wanderers": ["Wolves", "Wolverhampton"],
    "Crystal Palace": ["Crystal Palace", "Palace"],
    "Nottingham Forest": ["Nottingham Forest", "Forest", "NFFC"],
    "Fulham": ["Fulham"],
    "Brentford": ["Brentford"],
    "Bournemouth": ["Bournemouth", "AFC Bournemouth"],
    "Everton": ["Everton", "Toffees"],
    "Leicester City": ["Leicester", "Leicester City", "Foxes"],
    "Ipswich Town": ["Ipswich", "Ipswich Town"],
    "Southampton": ["Southampton", "Saints"],
    "Leeds United": ["Leeds", "Leeds United"],
    "Burnley": ["Burnley"],
}


def get_team_search_names(team_name: str) -> List[str]:
    """Get all possible names for a team."""
    for canonical, aliases in TEAM_ALIASES.items():
        if team_name in aliases or canonical.lower() in team_name.lower():
            return aliases
    # Fallback: use the name as-is plus short version
    return [team_name, team_name.split()[0]]


def load_state() -> dict:
    """Load match state from file."""
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE) as f:
                return json.load(f)
        except:
            pass
    return {"matches": {}, "posted_goals": []}


def save_state(state: dict):
    """Save match state to file."""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)


def fetch_live_matches() -> List[dict]:
    """Fetch current PL matches from ESPN."""
    try:
        resp = requests.get(ESPN_PL_URL, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        
        matches = []
        for event in data.get('events', []):
            status = event.get('status', {}).get('type', {}).get('name', '')
            
            # Only care about live matches
            if status not in ['STATUS_IN_PROGRESS', 'STATUS_HALFTIME', 'STATUS_FIRST_HALF', 'STATUS_SECOND_HALF']:
                continue
            
            comp = event.get('competitions', [{}])[0]
            teams = comp.get('competitors', [])
            
            if len(teams) != 2:
                continue
            
            # ESPN puts home team first sometimes, away first other times
            # Check homeAway field
            home_team = None
            away_team = None
            for t in teams:
                if t.get('homeAway') == 'home':
                    home_team = t
                else:
                    away_team = t
            
            if not home_team or not away_team:
                home_team, away_team = teams[0], teams[1]
            
            matches.append({
                'id': event.get('id'),
                'home_team': home_team.get('team', {}).get('displayName', ''),
                'away_team': away_team.get('team', {}).get('displayName', ''),
                'home_score': int(home_team.get('score', 0) or 0),
                'away_score': int(away_team.get('score', 0) or 0),
                'status': status,
                'minute': event.get('status', {}).get('displayClock', ''),
            })
        
        return matches
    except Exception as e:
        print(f"❌ ESPN API error: {e}")
        return []


def detect_goals(current_matches: List[dict], prev_state: dict) -> List[dict]:
    """Compare current scores to previous state, return new goals.
    
    When multiple goals detected at once (ESPN lag), we generate INCREMENTAL scores
    so each goal has a unique score for deduplication and Reddit search.
    Order assumption: home goals first, then away goals (arbitrary but consistent).
    """
    goals = []
    prev_matches = prev_state.get('matches', {})
    
    for match in current_matches:
        match_id = match['id']
        prev = prev_matches.get(match_id, {})
        
        prev_home = prev.get('home_score', 0)
        prev_away = prev.get('away_score', 0)
        
        # Track running score for incremental assignment
        running_home = prev_home
        running_away = prev_away
        
        # Check for new home goals (process these first)
        if match['home_score'] > prev_home:
            for i in range(match['home_score'] - prev_home):
                running_home = prev_home + i + 1
                goals.append({
                    'match_id': match_id,
                    'scorer_team': match['home_team'],
                    'other_team': match['away_team'],
                    'new_score': f"{running_home}-{prev_away}",  # Incremental score AFTER this goal
                    'home_team': match['home_team'],
                    'away_team': match['away_team'],
                    'minute': match['minute'],
                })
        
        # Check for new away goals (after home goals in our assumed order)
        if match['away_score'] > prev_away:
            for i in range(match['away_score'] - prev_away):
                running_away = prev_away + i + 1
                goals.append({
                    'match_id': match_id,
                    'scorer_team': match['away_team'],
                    'other_team': match['home_team'],
                    'new_score': f"{match['home_score']}-{running_away}",  # Use final home score, incremental away
                    'home_team': match['home_team'],
                    'away_team': match['away_team'],
                    'minute': match['minute'],
                })
    
    return goals


def search_reddit_for_goal(goal: dict, wait_seconds: int = 90) -> Optional[dict]:
    """Search Reddit for a goal clip."""
    
    if wait_seconds > 0:
        print(f"  ⏳ Waiting {wait_seconds}s for clip to appear...")
        time.sleep(wait_seconds)
    
    home = goal['home_team']
    away = goal['away_team']
    score = goal['new_score']
    
    # Get search variations
    home_names = get_team_search_names(home)
    away_names = get_team_search_names(away)
    
    # Build search queries - multiple strategies
    queries = []
    
    # Short team names
    short_home = home_names[0] if home_names else home.split()[0]
    short_away = away_names[0] if away_names else away.split()[0]
    
    # Strategy 1: Both teams
    queries.append(f"{short_home} {short_away}")
    
    # Strategy 2: Team + score digits
    h_score, a_score = score.split('-')
    queries.append(f"{short_home} {h_score}")
    queries.append(f"{short_away} {a_score}")
    
    # Strategy 3: Just browse new posts (most reliable)
    queries.append("")  # Empty = just browse /new
    
    headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'}
    
    for query in queries:
        try:
            if query:
                url = f"https://www.reddit.com/r/soccer/search.json?q={query}&restrict_sr=1&sort=new&limit=25&t=day"
            else:
                # Browse new posts directly
                url = "https://www.reddit.com/r/soccer/new.json?limit=50"
            
            resp = requests.get(url, headers=headers, timeout=15)
            
            if not resp.ok:
                continue
            
            data = resp.json()
            posts = data.get('data', {}).get('children', [])
            
            for post in posts:
                p = post['data']
                title = p.get('title', '')
                post_url = p.get('url', '')
                created = p.get('created_utc', 0)
                
                # Must have video
                has_video = any(h in post_url for h in ['streamable', 'streamja', 'streamff', 'streamin', 'v.redd.it'])
                if not has_video:
                    continue
                
                # Must look like a goal (has score pattern - allow spaces around hyphen)
                if not re.search(r'\[?\d\]?\s*-\s*\[?\d\]?', title):
                    continue
                
                # Must have minute marker (allow invisible Unicode LTR/RTL marks between digit and quote)
                if not re.search(r"\d+[\u200e\u200f]*['+]", title):
                    continue
                
                # Must mention both teams (loosely)
                title_lower = title.lower()
                home_match = any(n.lower() in title_lower for n in home_names)
                away_match = any(n.lower() in title_lower for n in away_names)
                
                if home_match and away_match:
                    # Check if score matches (loosely)
                    # Title might have [2]-1 or 2-[1] format, with optional spaces around hyphen
                    score_in_title = re.search(r'\[?(\d)\]?\s*-\s*\[?(\d)\]?', title)
                    if score_in_title:
                        title_h, title_a = score_in_title.groups()
                        if (title_h == h_score and title_a == a_score) or \
                           (title_h == a_score and title_a == h_score):  # Teams might be reversed
                            print(f"  ✅ Found clip: {title[:60]}...")
                            return {
                                'title': title,
                                'url': post_url,
                                'permalink': f"https://reddit.com{p.get('permalink', '')}",
                                'post_data': p,
                            }
            
            time.sleep(1)  # Rate limit between searches
            
        except Exception as e:
            print(f"  ⚠️ Search error: {e}")
    
    print(f"  ❌ No clip found for {home} vs {away}")
    return None


def run_detector(verbose: bool = True):
    """Main detector loop - run once."""
    from goal_watcher import post_to_discord
    from league_rosters import get_random_persona_message, get_fantasy_context
    
    if verbose:
        print("=" * 60)
        print("GOAL DETECTOR")
        print("=" * 60)
        print(f"Time: {datetime.now(timezone.utc).strftime('%H:%M UTC')}")
        print()
    
    # Load previous state
    state = load_state()
    
    # Fetch current matches
    matches = fetch_live_matches()
    
    if verbose:
        print(f"Live PL matches: {len(matches)}")
        for m in matches:
            print(f"  {m['home_team']} {m['home_score']}-{m['away_score']} {m['away_team']} ({m['minute']})")
    
    # Detect new goals
    goals = detect_goals(matches, state)
    
    if verbose:
        print(f"\nNew goals detected: {len(goals)}")
    
    # Update state with current scores
    state['matches'] = {m['id']: {
        'home_team': m['home_team'],
        'away_team': m['away_team'],
        'home_score': m['home_score'],
        'away_score': m['away_score'],
    } for m in matches}
    
    # Process each goal
    posted = 0
    for goal in goals:
        # Include minute bucket in goal_id so disallowed goals at 87' don't block real goals at 97'
        # Extract numeric minute from display string like "45'+2" or "90'"
        minute_str = goal.get('minute', '0')
        minute_num = int(re.search(r'\d+', minute_str).group()) if re.search(r'\d+', minute_str) else 0
        minute_bucket = minute_num // 10  # 0-9, 10-19, ..., 80-89, 90-99
        
        goal_id = f"{goal['match_id']}_{goal['new_score']}_{goal['scorer_team']}_{minute_bucket}"
        
        # Skip if already posted
        if goal_id in state.get('posted_goals', []):
            continue
        
        print(f"\n⚽ GOAL! {goal['home_team']} {goal['new_score']} {goal['away_team']}")
        print(f"   Scorer: {goal['scorer_team']}")
        
        # Search Reddit for clip — try immediately first, then wait if needed
        clip = search_reddit_for_goal(goal, wait_seconds=0)
        if not clip:
            # Clip not on Reddit yet, wait and retry
            clip = search_reddit_for_goal(goal, wait_seconds=45)
        
        if clip:
            # Extract scorer name from title (format: "Team A 1-0 Team B - Scorer Name 45'")
            scorer_name = ""
            title_parts = clip['title'].split(' - ')
            if len(title_parts) >= 2:
                scorer_part = title_parts[-1]  # "Scorer Name 45' (great goal)"
                scorer_name = re.sub(r"\d+['+].*", "", scorer_part).strip()
                # Clean up parentheticals like "(own goal)", "(penalty)", "(great goal)"
                scorer_name = re.sub(r"\s*\([^)]*\)\s*", " ", scorer_name).strip()
            
            # Generate drunk Russian commentary (for the whole group)
            match_info = f"{goal['home_team']} {goal['new_score']} {goal['away_team']}"
            
            if scorer_name:
                # Check if scorer is on anyone's fantasy team
                fantasy_info = get_fantasy_context(scorer_name)
                
                if verbose:
                    print(f"   Scorer: {scorer_name}")
                    if fantasy_info:
                        owner = fantasy_info.get('owner', 'Unknown')
                        is_yours = fantasy_info.get('is_yours', False)
                        status = "YOUR PLAYER! 🔥" if is_yours else f"({owner}'s player)"
                        print(f"   Fantasy: {status}")
                
                custom_message = get_random_persona_message(scorer_name, match_info, fantasy_info)
            else:
                # Fallback if we can't parse scorer name
                custom_message = f"⚽ GOAL!!\n{match_info}\n\nGet in there comrade!! 🔥"
            
            # Post to Discord
            success = post_to_discord(
                custom_message,
                clip['url'],
                clip['permalink'],
                clip.get('post_data')
            )
            
            if success:
                state.setdefault('posted_goals', []).append(goal_id)
                # Keep only last 100 posted goals
                state['posted_goals'] = state['posted_goals'][-100:]
                posted += 1
        
        # INCREMENTAL SAVE: Save state after EACH goal to prevent data loss on timeout
        # This ensures if script is killed mid-run, we don't re-process already-handled goals
        save_state(state)
    
    # Final state save (redundant but safe)
    save_state(state)
    
    if verbose:
        print()
        print("=" * 60)
        print(f"COMPLETE — {posted} goal(s) posted")
        print("=" * 60)
    
    return posted


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="PL Goal Detector")
    parser.add_argument("--quiet", action="store_true", help="Less output")
    parser.add_argument("--test", action="store_true", help="Test mode - simulate a goal")
    args = parser.parse_args()
    
    if args.test:
        # Simulate finding a goal
        print("Testing goal search...")
        goal = {
            'home_team': 'Manchester United',
            'away_team': 'Fulham',
            'new_score': '3-2',
            'scorer_team': 'Manchester United',
            'minute': "90'+4",
        }
        clip = search_reddit_for_goal(goal, wait_seconds=0)
        if clip:
            print(f"Found: {clip['title']}")
            print(f"URL: {clip['url']}")
    else:
        run_detector(verbose=not args.quiet)
