# 🎵 Audio Fingerprinting

A Shazam-inspired song recognition system built as an **EE200** course project. Upload a short audio clip (or a batch of clips) and the app identifies the song using spectrogram peaks and hash-based fingerprint matching, showing every intermediate step along the way.

## 🚀 Live Demo
The application is deployed on Render:

🔗 https://audio-fingerprinting-1.onrender.com/


> **Notes**
> - The app can only recognize songs that are in the fingerprint database. For the best experience, upload one of the sample clips from [`query_clips/`](query_clips) or a short clip cut from a song in [`songs/`](songs).
> - Only the first 20 seconds of an upload are analysed, which is plenty for a match.
> - On the free Render plan the app goes to sleep when idle, so the first load can take about a minute.

## ✨ Features

- 🎵 Recognizes songs from short audio clips
- 📂 Single and batch query identification
- 🖥️ Interactive Streamlit interface
- 📊 Shows the intermediate results: spectrogram, constellation map and offset histogram
- ⚡ Fast matching with hash-based fingerprints
- 💾 Pre-computed fingerprint database for quick lookups

## 📸 Screenshots

<p align="center">
  <img src="images/app_interface.jpeg" width="600" alt="App interface">
</p>
<p align="center"><em>App interface</em></p>

<p align="center">
  <img src="images/batch_identification_page.jpeg" width="600" alt="Batch identification">
</p>
<p align="center"><em>Batch identification</em></p>

🎬 A short walkthrough is available in [`images/demo.mp4`](images/demo.mp4).

### Intermediate steps in identification

<p align="center">
  <img src="images/spectrogram.jpeg" width="500" alt="Spectrogram">
</p>
<p align="center"><em>1. Spectrogram of the query clip</em></p>

<p align="center">
  <img src="images/constellation_maps.jpeg" width="500" alt="Constellation map">
</p>
<p align="center"><em>2. Constellation map of spectral peaks</em></p>


<p align="center">
  <img src="https://github.com/user-attachments/assets/333388ce-6d86-4610-b5c9-5b118924aa55" width="500" alt="Offset histogram">
</p>
<p align="center"><em>3. Offset histogram – a sharp peak means a confident match</em></p>

## 🧠 How It Works

**Indexing (done once, ahead of time)**
1. Load every song from the `songs/` folder and convert it to mono.
2. Compute a spectrogram for each song (time–frequency representation).
3. Pick the prominent local maxima (spectral peaks) to form a constellation map.
4. Pair nearby peaks and hash each pair as `(frequency 1, frequency 2, time difference)`.
5. Store all hashes in a database, together with the song name and the time each hash occurs.

**Identifying a clip**
1. Run the same spectrogram → peaks → hashes pipeline on the query clip.
2. Look up each query hash in the database.
3. For every match, compute the time offset between the song and the query.
4. Build a histogram of offsets per song: the right song produces a strong peak at one consistent offset.
5. Show the best match together with all intermediate plots.

## 💻 Run Locally

```bash
git clone https://github.com/saniyachandrakar21-oss/Audio_Fingerprinting.git
cd Audio_Fingerprinting
pip install -r requirements.txt
streamlit run app1.py
```

Python 3.11 is recommended (the pinned `numba` / `llvmlite` versions do not support newer releases).

## 📁 Project Structure

```
├── app1.py                 # Streamlit app (Library, Identify and Batch tabs)
├── fingerprint_engine.py   # Spectrograms, peak picking, hashing, matching
├── compact_db.py           # Memory-light database loader and matcher used for deployment
├── database.pkl            # Pre-computed fingerprint database (original format)
├── database_compact.npz    # Same database in a compact NumPy format
├── library_data.pkl        # Pre-computed plots for the Library tab
├── songs/                  # Songs that are indexed in the database
├── query_clips/            # Sample clips to try in the app
├── images/                 # Screenshots and demo video
└── requirements.txt
```

## 🛠️ Tech Stack

| Category | Technologies |
| --- | --- |
| **Language** | Python 3 |
| **Web App** | Streamlit |
| **Audio I/O** | SoundFile |
| **Signal Processing** | SciPy |
| **Peak Detection** | scikit-image |
| **Numerical Computing / Data** | NumPy, pandas |
| **Visualization** | Matplotlib |
| **Data Storage** | Pickle (`database.pkl`), NumPy `.npz` (`database_compact.npz`) |
| **Deployment** | Render, Hugging Face Spaces |

## ⚠️ Limitations

- Only songs that were indexed in the database can be recognized.
- Very short or very noisy clips may not produce enough matching hashes for a confident result.

## 👩‍💻 Authors

[Niharika](https://huggingface.co/pathriniharika) and [Saniya](https://github.com/saniyachandrakar21-oss)
