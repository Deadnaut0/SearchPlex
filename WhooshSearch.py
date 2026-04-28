import os
from whoosh.fields import Schema, TEXT, ID
from whoosh.index import create_in, open_dir
from whoosh.qparser import QueryParser
import shutil

class WhooshSearch:
    def __init__(self, index_dir="whoosh_index"):
        # Load documents from text_documents folder
        self.documents = []
        self.document_paths = []
        self._load_documents_from_folder()
        
        self.index_dir = index_dir
        self.index_created = False
        self.indexed_count = 0
        self.max_documents = len(self.documents)
        
        # Create schema for indexing
        self.schema = Schema(
            id=ID(stored=True),
            content=TEXT(stored=True),
            filepath=TEXT(stored=True)
        )
        
        # Initialize or open index
        self._initialize_index()
    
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
    
    def _initialize_index(self):
        """Initialize the Whoosh index"""
        if not os.path.exists(self.index_dir):
            os.makedirs(self.index_dir)
            self.index = create_in(self.index_dir, self.schema)
            self.index_created = True
            self.indexed_count = 0
        else:
            try:
                self.index = open_dir(self.index_dir)
                # Verify schema has filepath field - if not, recreate index
                if 'filepath' not in self.index.schema.names():
                    raise ValueError("Schema mismatch: filepath field not found")
                # Count existing documents
                self.indexed_count = self.index.doc_count_all()
                self.index_created = True
            except Exception as e:
                # Recreate index if there's any schema issue
                shutil.rmtree(self.index_dir)
                os.makedirs(self.index_dir)
                self.index = create_in(self.index_dir, self.schema)
                self.index_created = True
                self.indexed_count = 0
    
    def index_documents(self):
        """Index documents if not already indexed"""
        if self.indexed_count >= self.max_documents:
            return {"status": "full", "indexed_count": self.indexed_count}
        
        writer = self.index.writer()
        
        # Index remaining documents
        for i in range(self.indexed_count, self.max_documents):
            writer.add_document(
                id=str(i),
                content=self.documents[i],
                filepath=self.document_paths[i] if i < len(self.document_paths) else "Unknown"
            )
        
        writer.commit()
        self.indexed_count = self.max_documents
        
        return {"status": "indexed", "indexed_count": self.indexed_count}
    
    def search(self, query_string):
        """Search the index for documents matching the query"""
        if self.indexed_count == 0:
            # Auto-index documents on first search
            self.index_documents()
        
        # Reopen the index to get latest changes
        try:
            self.index = open_dir(self.index_dir)
        except:
            pass
        
        # Parse and execute query
        qp = QueryParser("content", self.schema)
        query = qp.parse(query_string)
        
        results = []
        with self.index.searcher() as searcher:
            matches = searcher.search(query, limit=None)
            for match in matches:
                results.append({
                    'document': match['content'],
                    'id': match['id'],
                    'score': match.score,
                    'filepath': match.get('filepath', 'Unknown')
                })
        
        # Sort by score
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results
    
    def get_index_status(self):
        """Get the current indexing status"""
        return {
            "indexed_count": self.indexed_count,
            "max_documents": self.max_documents,
            "is_full": self.indexed_count >= self.max_documents
        }
    
    def get_documents(self):
        """Return all documents"""
        return self.documents
    
    def reset_index(self):
        """Reset the index"""
        if os.path.exists(self.index_dir):
            shutil.rmtree(self.index_dir)
        self._initialize_index()


if __name__ == "__main__":
    # Test the Whoosh search
    search = WhooshSearch()
    
    print("Indexing documents...")
    status = search.index_documents()
    print(f"Index status: {status}")
    
    query = "python programming"
    print(f"\nSearch results for: '{query}'")
    print("-" * 80)
    
    results = search.search(query)
    for i, result in enumerate(results[:3], 1):
        print(f"{i}. Score: {result['score']:.4f}")
        print(f"   {result['document']}\n")
