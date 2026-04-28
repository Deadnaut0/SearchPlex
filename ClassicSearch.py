import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
import os
from pathlib import Path

# Download required NLTK data
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class ClassicSearch:
    def __init__(self):
        # Load documents from text_documents folder
        self.documents = []
        self.document_paths = []
        self._load_documents_from_folder()
        
        self.stop_words = set(stopwords.words('english'))
        self.vectorizer = TfidfVectorizer(stop_words='english', lowercase=True)
        self.tfidf_matrix = None
        self.fitted = False
        
    def _load_documents_from_folder(self):
        """Load documents from text_documents folder"""
        text_dir = "text_documents"
        if os.path.exists(text_dir):
            for filename in sorted(os.listdir(text_dir)):
                if filename.endswith('.txt'):
                    filepath = os.path.join(text_dir, filename)
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            content = f.read()
                            self.documents.append(content)
                            self.document_paths.append(filepath)
                    except Exception as e:
                        print(f"Error loading {filepath}: {e}")
        
        # Fallback to default documents if folder is empty
        if not self.documents:
            self.documents = [
                "Python is a powerful programming language for data science and machine learning applications.",
                "Artificial intelligence and deep learning are transforming the world of technology today.",
                "Natural language processing helps computers understand human communication and text analysis.",
                "Web development with Flask and Django makes building web applications fast and easy.",
                "Database management systems store and retrieve data efficiently for modern applications.",
                "Cloud computing provides scalable infrastructure for hosting applications and services.",
                "Cybersecurity is important for protecting sensitive information and preventing data breaches.",
                "Mobile applications are developed using frameworks like React Native and Flutter today.",
                "Data visualization tools help users understand complex data through interactive charts and graphs.",
                "APIs are essential for building scalable systems that communicate between different software components."
            ]
            self.document_paths = [f"default_{i}" for i in range(len(self.documents))]
        
    def fit_documents(self):
        """Fit the TF-IDF vectorizer on the documents"""
        if not self.fitted:
            self.tfidf_matrix = self.vectorizer.fit_transform(self.documents)
            self.fitted = True
    
    def search(self, query):
        """Search for documents matching the query"""
        if not self.fitted:
            self.fit_documents()
        
        # Transform query using the same vectorizer
        query_vector = self.vectorizer.transform([query])
        
        # Calculate cosine similarity
        similarities = query_vector.dot(self.tfidf_matrix.T).toarray().flatten()
        
        # Get top matching documents (sorted by similarity)
        top_indices = np.argsort(similarities)[::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0:  # Only include documents with non-zero similarity
                results.append({
                    'document': self.documents[idx],
                    'similarity': similarities[idx],
                    'index': idx,
                    'filepath': self.document_paths[idx] if idx < len(self.document_paths) else 'Unknown'
                })
        
        return results
    
    def get_documents(self):
        """Return all documents"""
        return self.documents


if __name__ == "__main__":
    # Test the classic search
    search = ClassicSearch()
    query = "python programming"
    results = search.search(query)
    
    print(f"Search results for: '{query}'")
    print("-" * 80)
    for i, result in enumerate(results[:3], 1):
        print(f"{i}. Similarity: {result['similarity']:.4f}")
        print(f"   {result['document']}\n")
