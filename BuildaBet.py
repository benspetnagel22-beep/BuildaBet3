# buildbet.py
import streamlit as st
import pandas as pd
import requests
from bs4 import BeautifulSoup

# --- API Key ---
API_KEY = "30838192404ab22d79cbc4b13460279d"
HEADERS = {"x-apisports-key": API_KEY}

# --- Session state ---
for key in ['page','sport','game','team']:
    if key not in st.session_state:
        st.session_state[key] = None
if st.session_state['page'] is None:
    st.session_state['page'] = 'home'

# --- Team logos ---
TEAM_LOGOS = {
    "KC":"https://a.espncdn.com/i/teamlogos/nfl/500/kc.png",
    "BUF":"https://a.espncdn.com/i/teamlogos/nfl/500/buf.png",
    "NE":"https://a.espncdn.com/i/teamlogos/nfl/500/ne.png",
    "MIA":"https://a.espncdn.com/i/teamlogos/nfl/500/mia.png",
    "LAL":"https://a.espncdn.com/i/teamlogos/nba/500/lal.png",
    "GSW":"https://a.espncdn.com/i/teamlogos/nba/500/gs.png",
    "BKN":"https://a.espncdn.com/i/teamlogos/nba/500/bkn.png",
    "MIL":"https://a.espncdn.com/i/teamlogos/nba/500/mil.png",
    "NYY":"https://a.espncdn.com/i/teamlogos/mlb/500/nyy.png",
    "BOS":"https://a.espncdn.com/i/teamlogos/mlb/500/bos.png",
    "LAD":"https://a.espncdn.com/i/teamlogos/mlb/500/lad.png",
    "SF":"https://a.espncdn.com/i/teamlogos/mlb/500/sf.png"
}

# --- Error-safe fetch ---
def safe_fetch(url, headers=None, params=None):
    try:
        r = requests.get(url, headers=headers, params=params, timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return None

# --- Fetch games ---
def fetch_games(sport):
    league_ids = {"NFL":3,"NBA":12,"MLB":1,"CFB":None}
    league = league_ids.get(sport)
    if league is None:
        return fetch_cfb_games()
    url = f"https://v1.api-sports.io/fixtures?league={league}&season=2025"
    data = safe_fetch(url, headers=HEADERS)
    games = []
    if data and "response" in data:
        for g in data["response"]:
            home = g["teams"]["home"]["name"]
            away = g["teams"]["away"]["name"]
            fixture_time = g["fixture"].get("date","TBD").split("T")[1][:5] if "fixture" in g else "TBD"
            game_id = str(g["fixture"]["id"]) if "fixture" in g else "unknown"
            games.append({"home":home,"away":away,"time":fixture_time,"id":game_id})
    return games

# --- Fetch odds ---
def fetch_odds(game_id):
    url = f"https://v1.api-sports.io/odds?fixture={game_id}"
    data = safe_fetch(url, headers=HEADERS)
    if data and "response" in data:
        return data["response"]
    return []

# --- Fetch CFB games ---
def fetch_cfb_games():
    url = "https://www.espn.com/college-football/scoreboard"
    try:
        r = requests.get(url, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        games = []
        for game_div in soup.find_all('section', class_='Scoreboard'):
            teams = game_div.find_all('span', class_='sb-team-short')
            time_tag = game_div.find('span', class_='sb-date')
            if len(teams)==2:
                home, away = teams[0].text, teams[1].text
                time = time_tag.text if time_tag else "TBD"
                game_id = f"{home}_{away}"
                games.append({"home":home,"away":away,"time":time,"id":game_id})
        return games
    except Exception as e:
        st.error(f"Error fetching CFB games: {e}")
        return []

# --- Fetch player stats (simulated if needed) ---
def fetch_player_stats(team, sport):
    # Placeholder: in real version fetch from API-Sports or CFB API
    return [
        {"id":1,"name":"Player1","pass_yards":250,"rush_yards":50,"rec_yards":30,"points":10,"assists":5,"rebounds":2,"image":"https://via.placeholder.com/50","injury":"Healthy"},
        {"id":2,"name":"Player2","pass_yards":300,"rush_yards":30,"rec_yards":60,"points":12,"assists":7,"rebounds":3,"image":"https://via.placeholder.com/50","injury":"Healthy"}
    ]

# --- Streamlit UI ---
st.set_page_config(page_title="Build a Bet", layout="wide")
st.title("🎲 Build a Bet")

# --- Home ---
if st.session_state['page']=='home':
    st.markdown("### What sport would you like to bet on?")
    col1,col2 = st.columns(2)
    col3,col4 = st.columns(2)
    with col1:
        if st.button("NFL 🏈"): st.session_state.update({'sport':'NFL','page':'games'}); st.experimental_rerun()
    with col2:
        if st.button("NBA 🏀"): st.session_state.update({'sport':'NBA','page':'games'}); st.experimental_rerun()
    with col3:
        if st.button("MLB ⚾️"): st.session_state.update({'sport':'MLB','page':'games'}); st.experimental_rerun()
    with col4:
        if st.button("CFB 🏟"): st.session_state.update({'sport':'CFB','page':'games'}); st.experimental_rerun()

# --- Games Page ---
elif st.session_state['page']=='games':
    sport = st.session_state['sport']
    st.header(f"{sport} Games Today")
    games = fetch_games(sport)
    if not games:
        st.info("No games found.")
    else:
        cols = st.columns(2)
        for idx,g in enumerate(games):
            col = cols[idx%2]
            home, away, time, game_id = g['home'], g['away'], g['time'], g['id']
            home_logo, away_logo = TEAM_LOGOS.get(home,""), TEAM_LOGOS.get(away,"")
            with col:
                st.markdown(f"""
                    <div style='border:1px solid #ddd; padding:10px; border-radius:10px; text-align:center; margin-bottom:10px;'>
                    <h3>{away} @ {home}</h3><p>{time}</p>
                    <div style='display:flex; justify-content:space-around; align-items:center;'>
                    <img src='{away_logo}' width='50'>
                    <img src='{home_logo}' width='50'>
                    </div></div>""", unsafe_allow_html=True)
                if st.button(f"See Bets for {away} @ {home}", key=game_id):
                    st.session_state.update({'game':game_id,'team':home,'page':'bets'})
                    st.experimental_rerun()
    if st.button("⬅ Back to Home"): st.session_state['page']='home'; st.experimental_rerun()

# --- Bets Page ---
elif st.session_state['page']=='bets':
    sport = st.session_state['sport']
    game_id = st.session_state['game']
    team = st.session_state['team']
    st.header(f"💰 Best Bets for Game: {game_id}")

    # Live Odds
    st.subheader("Live Odds")
    odds = fetch_odds(game_id)
    if odds:
        st.write(odds)
    else:
        st.write("No live odds available.")

    # Player Stats & Props
    st.subheader("Player Stats & Props")
    players = fetch_player_stats(team, sport)
    for p in players:
        st.image(p['image'], width=50)
        st.write(f"**{p['name']}**")
        st.write(f"Injury: {p['injury']}")
        st.write(f"Passing Yards: {p['pass_yards']}, Rushing Yards: {p['rush_yards']}, Receiving Yards: {p['rec_yards']}")
        st.write(f"Points: {p['points']}, Assists: {p['assists']}, Rebounds: {p['rebounds']}")
        st.write("---")

    if st.button("⬅ Back to Games"): st.session_state['page']='games'; st.experimental_rerun()
