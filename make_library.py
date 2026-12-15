import pickle
from fingerprint_engine import get_library_data

data = get_library_data("songs")
with open("library_data.pkl", "wb") as f:
    pickle.dump(data, f)
print("Saved", len(data), "songs")