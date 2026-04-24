import pandas as pd

movies = pd.read_csv("data/tmdb_5000_movies.csv")
credits = pd.read_csv("data/tmdb_5000_credits.csv")

merged = movies.merge(credits, left_on="id", right_on="movie_id")

merged = merged[[
    
        "original_title",
        "overview",
        "genres",
        "keywords",
        "tagline",
        "cast",
        "crew",
        "vote_average",
        "popularity"

]]

merged.to_csv("data/tmdb_merged.csv", index=False)

print("TMDB CSV files merged successfully")