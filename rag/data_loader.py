import pandas as pd
from langchain_core.documents import Document

def load_tmdb_data(path):
    df = pd.read_csv(path)

    documents = []
    for _, row in df.iterrows():
        content = f"""
Title: {row['original_title']}
Genres: {row['genres']}
Keywords: {row['keywords']}
Tagline: {row['tagline']}
Overview: {row['overview']}
Rating: {row['vote_average']}
Popularity: {row['popularity']}
Cast: {row['cast']}
Crew: {row['crew']}
"""
        documents.append(Document(page_content=content))

    return documents