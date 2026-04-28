# 🔍 SearchPlex - Multi-Modal Search Engine

A powerful desktop application for intelligent searching across **text documents**, **images**, and **audio files** simultaneously. SearchPlex implements dual-algorithm approaches (classic feature-based + semantic pattern-based) for each modality, providing flexibility between speed and accuracy.

## 📋 Features

### ✨ Multi-Modal Search
- **Text Search**: TF-IDF vectorization + Whoosh full-text indexing
- **Image Search**: HSV histogram + Canny edges + color complexity analysis
- **Audio Search**: MFCC features + spectral analysis + metadata patterns
- **Unified Interface**: Search across all modalities from a single app

### 🎯 Dual Algorithm Approaches
Each search type includes:
- **Classic Search**: Content-based feature extraction (accuracy-focused)
- **Semantic Search**: Pattern and metadata analysis (speed-focused)

### 🎨 Rich User Interface
- PyQt5-based GUI with tab-based navigation
- Split-pane layouts for easy result browsing
- Real-time media preview (images, audio playback)
- Similarity scores for ranking confidence
- Play/Pause/Stop audio controls

## 📁 Project Structure

```
proj 2/
├── Interface.py              # Main PyQt5 GUI application
├── ClassicSearch.py          # TF-IDF based text search
├── WhooshSearch.py           # Whoosh full-text indexing
├── ImageSearch.py            # Image feature extraction & search
├── AudioSearch.py            # Audio feature extraction & search
├── requirements.txt          # Python dependencies
├── README.md                 # This file
│
├── text_documents/           # Text files for searching
│   ├── 1_python_programming.txt
│   ├── 2_artificial_intelligence.txt
│   └── ... (10 total)
│
├── sample_images/            # Generated sample images
│   ├── red_shape.png
│   ├── blue_circle.png
│   └── ...
│
└── sample_audios/            # Audio files (MP3)
    ├── 1111.mp3
    ├── 2222.mp3
    └── ...
```

## 🚀 Installation

### 1. Clone or Download the Project
```bash
cd "path/to/proj 2"
```

### 2. Create Virtual Environment (Recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Download NLTK Data (Required for Text Search)
```bash
python -c "import nltk; nltk.download('stopwords')"
```

### 5. Prepare Sample Data
The application will automatically create sample data on first run:
- Text documents folder: `text_documents/` (10 sample .txt files)
- Images folder: `sample_images/` (auto-generated PNG files)
- Audio folder: `sample_audios/` (loads from existing MP3 files)

## 💻 Usage

### Launch the Application
```bash
python Interface.py
```

### Using the GUI

#### Text Search Tab
1. Enter a search query
2. Choose between:
   - **Classic Search**: TF-IDF similarity (fast, statistical)
   - **Semantic Search**: Whoosh BM25 ranking (very fast, probabilistic)
3. Click "Search" to find matching documents
4. Select a result to view full document content

#### Image Search Tab
1. Select an image as query
2. Choose between:
   - **Classic Search**: HSV color histogram + Canny edges (accurate)
   - **Semantic Search**: Dominant color + edge complexity (very fast)
3. Results display with similarity scores
4. Click a result to preview the image

#### Audio Search Tab
1. Select an audio file as query
2. Choose between:
   - **Classic Search**: MFCC + spectral features (accurate)
   - **Semantic Search**: Metadata + filename patterns (very fast)
3. Results show similarity scores
4. Use Play/Pause/Stop buttons for audio preview

### Running Individual Modules

#### Test Text Search
```bash
python ClassicSearch.py
```
Output: TF-IDF similarity scores for sample documents

#### Test Whoosh Search
```bash
python WhooshSearch.py
```
Output: BM25 ranking results from indexed documents

#### Test Image Search
```bash
python ImageSearch.py
```
Output: Similar images with feature-based rankings

#### Test Audio Search
```bash
python AudioSearch.py
```
Output: Similar audio files with feature scores

## 🧠 Algorithm Details

### TEXT SEARCH

#### Classic Search (TF-IDF)
**Process:**
1. Removes English stopwords (the, is, a, etc.) using NLTK
2. Converts each document into numerical vector using Term Frequency-Inverse Document Frequency
3. TF: How often a word appears in a document
4. IDF: How unique the word is across all documents (rare words get higher weight)
5. Transforms query into same vector space
6. Calculates cosine similarity (0-1 scale) between query and all documents
7. Returns results ranked by similarity score

**Libraries:** scikit-learn (TfidfVectorizer), NLTK, NumPy
**Strengths:** Fast, interpretable, good for keyword matching
**Weaknesses:** Doesn't understand context, only word frequency

#### Semantic Search (Whoosh/BM25)
**Process:**
1. Creates inverted index database of all documents
2. Defines schema: document ID, content, filepath
3. Uses BM25 scoring algorithm (advanced ranking beyond TF-IDF)
4. BM25 considers word saturation (diminishing returns for repeated words)
5. QueryParser interprets search queries intelligently
6. Returns documents ranked by BM25 relevance score

**Libraries:** Whoosh, BM25 algorithm
**Strengths:** Much faster for large document sets, better ranking, handles complex queries
**Weaknesses:** Requires indexing step, less flexible for one-off searches

---

### IMAGE SEARCH

#### Classic Search (OpenCV Feature Extraction)
**Process:**
1. Converts image from BGR to HSV color space (more perceptually meaningful)
2. Extracts two feature types:
   - **Color Histogram**: Counts pixels across 8x8x8 bins (512 total) in HSV space
   - **Edge Detection**: Uses Canny edge detector to find image boundaries
3. Normalizes features to 0-1 range
4. Compares query image with all samples using Hellinger distance
5. Converts distance to similarity (1 - distance)
6. Returns images ranked by similarity

**Libraries:** OpenCV (cv2), NumPy, Hellinger Distance
**Strengths:** Captures color and edge structure, fast, no training needed
**Weaknesses:** Sensitive to rotation/scaling, no semantic understanding

#### Semantic Search (Color + Complexity Analysis)
**Process:**
1. Extracts semantic features from query image:
   - **Dominant Color**: Calculates median HSV value (overall color tone)
   - **Edge Complexity**: Measures edge density (simple vs detailed)
2. For each sample image, calculates:
   - Color similarity: Distance between median HSV values (0-1)
   - Complexity similarity: Distance between edge densities (0-1)
3. **Weighted Combination**: 60% color similarity + 40% complexity similarity
4. Returns images ranked by combined semantic score

**Libraries:** OpenCV, NumPy
**Strengths:** Very fast, understands "similar" at semantic level
**Weaknesses:** Simplistic, loses fine details

---

### AUDIO SEARCH

#### Classic Search (Librosa Audio Features)
**Process:**
1. Loads audio file and extracts 43 detailed audio features:
   - **MFCC (26)**: Mel-Frequency Cepstral Coefficients (13 mean + 13 std) - how human ear perceives sound
   - **Spectral Centroid (2)**: Weighted avg frequency (mean + std) - where audio energy is centered
   - **Zero Crossing Rate (2)**: Signal sign changes (mean + std) - captures noise vs smooth music
   - **Spectral Rolloff (1)**: Frequency containing 85% of energy
   - **Chroma Features (12)**: 12 musical notes (C, C#, D...B) - harmonic content

2. Compares query audio with all samples using **hybrid similarity metric**:
   - 30% **Cosine Similarity**: Compares feature directions
   - 40% **Euclidean Distance**: Compares magnitude differences
   - 30% **Manhattan Distance**: Compares individual feature variations
3. Weighted combination provides better differentiation

**Libraries:** Librosa, SciPy, NumPy
**Strengths:** Captures actual audio characteristics, good differentiation, mimics music information retrieval
**Weaknesses:** Slower (requires audio decoding), complex features

#### Semantic Search (Metadata + Filename Patterns)
**Process:**
1. Extracts numeric IDs from filenames (e.g., 1111, 2222)
2. **Category Matching (40% weight)**:
   - Groups by ranges (1000s, 2000s, 3000s)
   - Same category = 1.0, different = 0.6

3. **Duration Similarity (30% weight)**:
   - Uses file size as duration proxy
   - Ratio: min(size1, size2) / max(size1, size2)

4. **Numeric Progression (30% weight)**:
   - Calculates numeric distance between IDs
   - Formula: 1.0 / (1.0 + distance × 0.01)

5. **Combined Score** = 0.4×category + 0.3×duration + 0.3×progression

**Libraries:** Python regex, NumPy
**Strengths:** Very fast (no audio processing), good for library organization
**Weaknesses:** Doesn't use actual audio content, metadata-dependent

---

## 📊 Comparison of Search Methods

| Aspect | Text Classic | Text Semantic | Image Classic | Image Semantic | Audio Classic | Audio Semantic |
|--------|--------------|---------------|---------------|----------------|---------------|----------------|
| **Speed** | Fast | Very Fast | Fast | Very Fast | Slow | Very Fast |
| **Accuracy** | Medium | Medium-High | Medium | Low | High | Low |
| **What it uses** | Word frequency | Full-text indexing | Colors + Edges | Colors + Complexity | Audio features | Metadata patterns |
| **Best for** | Finding docs | Large doc sets | Similar images | Color matching | Similar music | Organizing library |
| **Content Understanding** | Limited | Limited | No | No | Partial | No |
| **Main Library** | scikit-learn | Whoosh | OpenCV | OpenCV | Librosa | Python regex |

---

## 📦 Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| **nltk** | 3.9.4 | English stopword removal |
| **scikit-learn** | ≥1.5.0 | TF-IDF vectorization |
| **numpy** | ≥1.26.0 | Numerical computations, similarity |
| **whoosh** | 2.7.4 | Full-text indexing & BM25 scoring |
| **PyQt5** | 5.15.11 | Desktop GUI framework |
| **opencv-python** | 4.13.0+ | Image processing, HSV, edge detection |
| **librosa** | 0.11.0 | Audio feature extraction (MFCC, spectral) |
| **scipy** | 1.14.0+ | Signal processing, distance metrics |

---

## ⚙️ System Requirements

- **Python**: 3.10 or higher
- **OS**: Linux, macOS, or Windows
- **RAM**: 2GB minimum (4GB recommended)
- **Disk Space**: 500MB for dependencies

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'librosa'"
```bash
pip install librosa
```

### "QMediaPlayer: No such service" (Audio playback issues)
- Linux: `sudo apt-get install gstreamer1.0-plugins-base`
- macOS: `brew install gstreamer`

### "No documents found" in Text Search
- Ensure `text_documents/` folder exists and contains `.txt` files
- Check file encoding (must be UTF-8)

### Images not displaying
- Ensure `sample_images/` folder exists
- Verify image files are valid PNG/JPG/JPEG format

### Audio files not loading
- Ensure `sample_audios/` folder exists
- Verify MP3 files are valid and playable

---

## 📈 Performance Metrics

Based on sample data (10 documents, 10 images, 4 audio files):

| Operation | Speed | Notes |
|-----------|-------|-------|
| Text search query | 1-5ms | Classic method |
| Whoosh search | <1ms | Semantic method |
| Image search | 10-50ms | Per image comparison |
| Audio search | 50-200ms | Feature extraction required |
| GUI startup | 2-3s | Including index initialization |

---

## 🔮 Future Enhancements

- [ ] Deep learning-based semantic search using embeddings
- [ ] Advanced audio categorization (genre, mood detection)
- [ ] Cloud deployment (AWS/Azure)
- [ ] Real-time video search
- [ ] Multi-language text support
- [ ] Batch searching
- [ ] Search history and favorites
- [ ] Custom feature weighting

---

## 📝 Example Usage

### Text Search
```python
from ClassicSearch import ClassicSearch

search = ClassicSearch()
results = search.search("python programming")
for result in results[:3]:
    print(f"Similarity: {result['similarity']:.4f}")
    print(result['document'][:100])
```

### Image Search
```python
from ImageSearch import ImageSearch

img_search = ImageSearch()
results = img_search.classic_search("sample_images/red_shape.png")
for result in results[:3]:
    print(f"Similarity: {result['similarity']:.4f}")
```

### Audio Search
```python
from AudioSearch import AudioSearch

audio_search = AudioSearch()
results = audio_search.classic_search("sample_audios/1111.mp3")
for result in results[:3]:
    print(f"Similarity: {result['similarity']:.4f}")
```

---

## 📄 File Organization Guide

### Adding Text Documents
Place `.txt` files in `text_documents/` folder. Auto-loaded on next run.

### Adding Images
Place `.png`, `.jpg`, or `.jpeg` files in `sample_images/` folder.

### Adding Audio Files
Place `.mp3` files in `sample_audios/` folder.

---

## 📄 License

This project is provided for educational and research purposes.

---

**SearchPlex** - Intelligent Multi-Modal Search for the Modern Era 🚀

### Add More Audio Samples
Update the `audio_metadata` list in `AudioSearch.py`

### Change Colors
Edit the stylesheet in `Interface.py` `apply_styles()` method

## ⚠️ Notes

- First run will auto-download NLTK stopwords
- Sample images are generated automatically on first run
- Whoosh index is created in `whoosh_index/` directory
- For audio features to work optimally, ensure librosa is installed
- Image and audio uploads should be in standard formats (PNG/JPG for images, MP3/WAV for audio)

## 🐛 Troubleshooting

### NLTK Download Fails
```bash
python -c "import nltk; nltk.download('stopwords')"
```

### LibROSA Not Working
```bash
pip install librosa --upgrade
```

### PyQt5 Display Issues
- Ensure you're running on a system with display support
- For remote systems, use X11 forwarding

## 📝 Example Queries

### Text Search
- "python programming"
- "artificial intelligence"
- "web development"
- "cloud computing"

### Image Upload
- PNG, JPG, JPEG, BMP images

### Audio Upload
- MP3, WAV, FLAC, OGG files

## 🎓 Learning Resources

- [NLTK Documentation](https://www.nltk.org/)
- [Scikit-learn TF-IDF](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [Whoosh Documentation](https://whoosh.readthedocs.io/)
- [OpenCV Python Tutorials](https://docs.opencv.org/master/d9/df8/tutorial_root.html)
- [PyQt5 Documentation](https://doc.qt.io/qt-5/index.html)

## 📄 License

This project is provided as-is for educational purposes.

## 👨‍💻 Author

Created with ❤️ for efficient multi-modal search capabilities

---

**Happy Searching! 🔍**
