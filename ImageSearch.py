import cv2
import numpy as np
from pathlib import Path
import os

class ImageSearch:
    def __init__(self):
        # Create sample images in a "sample_images" directory
        self.sample_images_dir = "sample_images"
        self.create_sample_images()
        self.sample_images = self.load_sample_images()
    
    def create_sample_images(self):
        """Create sample images for demonstration"""
        if not os.path.exists(self.sample_images_dir):
            os.makedirs(self.sample_images_dir)
            
            # Create 10 sample images with different patterns
            sample_descriptions = [
                ("red_shape.png", "red rectangle"),
                ("blue_circle.png", "blue circle"),
                ("green_lines.png", "green lines"),
                ("yellow_triangle.png", "yellow triangle"),
                ("purple_gradient.png", "purple gradient"),
                ("orange_squares.png", "orange squares"),
                ("cyan_waves.png", "cyan waves"),
                ("pink_dots.png", "pink dots"),
                ("brown_texture.png", "brown texture"),
                ("gray_pattern.png", "gray pattern")
            ]
            
            for filename, description in sample_descriptions:
                filepath = os.path.join(self.sample_images_dir, filename)
                if not os.path.exists(filepath):
                    img = self._create_sample_image(description)
                    cv2.imwrite(filepath, img)
    
    def _create_sample_image(self, description):
        """Create a sample image based on description"""
        img = np.ones((300, 300, 3), dtype=np.uint8) * 255
        
        if "red" in description.lower():
            cv2.rectangle(img, (50, 50), (250, 250), (0, 0, 255), -1)
        elif "blue" in description.lower():
            cv2.circle(img, (150, 150), 100, (255, 0, 0), -1)
        elif "green" in description.lower():
            for i in range(0, 300, 20):
                cv2.line(img, (0, i), (300, i), (0, 255, 0), 2)
        elif "yellow" in description.lower():
            pts = np.array([[150, 50], [250, 250], [50, 250]], np.int32)
            cv2.polylines(img, [pts], True, (0, 255, 255), -1)
        elif "purple" in description.lower():
            for i in range(300):
                intensity = int((i / 300) * 255)
                cv2.line(img, (i, 0), (i, 300), (255, 0, intensity), 1)
        elif "orange" in description.lower():
            for x in range(50, 250, 40):
                for y in range(50, 250, 40):
                    cv2.rectangle(img, (x, y), (x+30, y+30), (0, 165, 255), -1)
        elif "cyan" in description.lower():
            for i in range(0, 300, 30):
                cv2.circle(img, (i % 300, i), 20, (255, 255, 0), -1)
        elif "pink" in description.lower():
            for i in range(0, 300, 15):
                for j in range(0, 300, 15):
                    cv2.circle(img, (i, j), 5, (255, 0, 255), -1)
        elif "brown" in description.lower():
            for i in range(0, 300, 10):
                cv2.line(img, (i, 0), (i+50, 300), (42, 82, 165), 1)
        elif "gray" in description.lower():
            for i in range(50, 250, 30):
                cv2.rectangle(img, (i, i), (i+20, i+20), (128, 128, 128), -1)
        
        return img
    
    def load_sample_images(self):
        """Load all sample images"""
        images = []
        for filename in os.listdir(self.sample_images_dir):
            if filename.endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                filepath = os.path.join(self.sample_images_dir, filename)
                img = cv2.imread(filepath)
                if img is not None:
                    images.append({
                        'path': filepath,
                        'filename': filename,
                        'image': img,
                        'description': filename.replace('.png', '').replace('_', ' ')
                    })
        return images
    
    def extract_features(self, image):
        """Extract features from an image"""
        # Convert to HSV for better color detection
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Extract histogram features
        hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256])
        hist = cv2.normalize(hist, hist).flatten()
        
        # Edge detection
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 100, 200)
        edge_hist = cv2.calcHist([edges], [0], None, [8], [0, 256])
        edge_hist = cv2.normalize(edge_hist, edge_hist).flatten()
        
        # Combine features
        features = np.concatenate([hist, edge_hist])
        return features
    
    def compute_similarity(self, features1, features2):
        """Compute similarity between two feature vectors using Hellinger distance"""
        # Normalize features
        features1 = features1 / (np.sum(features1) + 1e-10)
        features2 = features2 / (np.sum(features2) + 1e-10)
        
        # Hellinger distance
        similarity = np.sqrt(np.sum((np.sqrt(features1) - np.sqrt(features2)) ** 2)) / np.sqrt(2)
        return 1 - similarity  # Convert distance to similarity (0-1)
    
    def classic_search(self, query_image_path):
        """Classic image search using feature matching"""
        if not os.path.exists(query_image_path):
            return []
        
        query_img = cv2.imread(query_image_path)
        if query_img is None:
            return []
        
        query_features = self.extract_features(query_img)
        
        results = []
        for sample in self.sample_images:
            sample_features = self.extract_features(sample['image'])
            similarity = self.compute_similarity(query_features, sample_features)
            
            results.append({
                'path': sample['path'],
                'description': sample['description'],
                'similarity': float(similarity)
            })
        
        # Sort by similarity
        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results[:10]
    
    def semantic_search(self, query_image_path):
        """Semantic image search using dominant color analysis"""
        if not os.path.exists(query_image_path):
            return []
        
        query_img = cv2.imread(query_image_path)
        if query_img is None:
            return []
        
        # Extract dominant color from query image
        query_hsv = cv2.cvtColor(query_img, cv2.COLOR_BGR2HSV)
        query_color = np.median(query_hsv, axis=(0, 1))
        
        # Analyze edge density (complexity)
        gray = cv2.cvtColor(query_img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 100, 200)
        query_complexity = np.mean(edges) / 255.0
        
        results = []
        for sample in self.sample_images:
            sample_hsv = cv2.cvtColor(sample['image'], cv2.COLOR_BGR2HSV)
            sample_color = np.median(sample_hsv, axis=(0, 1))
            
            # Color distance in HSV space
            color_diff = np.linalg.norm(query_color - sample_color)
            color_similarity = 1 / (1 + color_diff / 255.0)  # Normalize to 0-1
            
            # Complexity similarity
            sample_gray = cv2.cvtColor(sample['image'], cv2.COLOR_BGR2GRAY)
            sample_edges = cv2.Canny(sample_gray, 100, 200)
            sample_complexity = np.mean(sample_edges) / 255.0
            complexity_diff = abs(query_complexity - sample_complexity)
            complexity_similarity = 1 - complexity_diff
            
            # Combined semantic similarity (weighted average)
            semantic_similarity = 0.6 * color_similarity + 0.4 * complexity_similarity
            
            results.append({
                'path': sample['path'],
                'description': sample['description'],
                'similarity': float(semantic_similarity)
            })
        
        # Sort by similarity
        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results[:10]
    
    def get_sample_images(self):
        """Get list of sample images"""
        return self.sample_images


if __name__ == "__main__":
    search = ImageSearch()
    
    # Test with a sample image
    if search.sample_images:
        test_image = search.sample_images[0]['path']
        print(f"Testing with: {test_image}")
        
        results = search.classic_search(test_image)
        print("\nClassic Search Results:")
        for i, result in enumerate(results[:5], 1):
            print(f"{i}. {result['description']} - Similarity: {result['similarity']:.4f}")
