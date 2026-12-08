import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL
import time
import pandas as pd
from nba_api.stats.endpoints import leaguegamefinder

load_dotenv(override=True)
url = URL.create(
    "postgresql+psycopg2",
    username = os.getenv("DB_USER"),
    password = os.getenv("DB_PASSWORD"),
    host = os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database = os.getenv("DB_NAME"),
)
engine = create_engine(url)

seasons = ["2023-24", "2024-25", "2025-26", "2026-27"]
frames = []

for season in seasons:
    finder = leaguegamefinder.LeagueGameFinder(
        season_nullable = season,
        season_type_nullable = "Regular Season",
        league_id_nullable = "00",
    )
    df = finder.get_data_frames()[0]
    df["SEASON"] = season
    frames.append(df)
    print(season, len(df), "rows")
    time.sleep(1)

games = pd.concat(frames, ignore_index = True)
games.columns = games.columns.str.lower()
games["game_date"] = pd.to_datetime(games["game_date"])

games.to_sql("team_games", engine, if_exists="replace", index = False)

print(f"Saved {len(games)} rows to team_games")