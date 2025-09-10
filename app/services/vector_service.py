import chromadb
from chromadb.config import Settings
import google.generativeai as genai
from app.core.config import settings
import logging
import numpy as np
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

# Configure Gemini for embeddings
genai.configure(api_key=settings.GEMINI_API_KEY)


class VectorService:
    """Service for vector database operations using ChromaDB"""
    
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.VECTOR_DB_PATH)
        self.collection = self.client.get_or_create_collection(
            name="jharkhand_tourism",
            metadata={"description": "Tourism content for Jharkhand"}
        )
    
    async def add_content(self, content_items: List[Dict[str, Any]]) -> bool:
        """Add content items to vector database"""
        try:
            documents = []
            metadatas = []
            ids = []
            embeddings = []
            
            for item in content_items:
                # Prepare document text for embedding
                doc_text = f"{item['title']} {item['description']} {item.get('detailed_text', '')}"
                documents.append(doc_text)
                
                # Prepare metadata
                metadata = {
                    'title': item['title'],
                    'category': item['type'],
                    'language': item.get('language', 'hi'),
                    'location_city': item.get('location', {}).get('city', ''),
                    'location_district': item.get('location', {}).get('district', ''),
                    'source_url': item['source_url'],
                    'confidence': item.get('confidence', 0.8)
                }
                metadatas.append(metadata)
                ids.append(item['id'])
                
                # Generate embedding using Gemini
                embedding = await self._generate_embedding(doc_text)
                embeddings.append(embedding)
            
            # Add to collection
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids,
                embeddings=embeddings
            )
            
            logger.info(f"Added {len(content_items)} items to vector database")
            return True
            
        except Exception as e:
            logger.error(f"Error adding content to vector database: {e}")
            return False
    
    async def search_similar(
        self,
        query: str,
        top_k: int = 5,
        filter_language: str = None,
        filter_category: str = None
    ) -> List[Dict[str, Any]]:
        """Search for similar content in vector database"""
        try:
            # Generate embedding for query
            query_embedding = await self._generate_embedding(query)
            
            # Build where clause for filtering
            where_clause = {}
            if filter_language:
                where_clause['language'] = filter_language
            if filter_category:
                where_clause['category'] = filter_category
            
            # Search in vector database
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_clause if where_clause else None,
                include=['documents', 'metadatas', 'distances']
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    result = {
                        'document': doc,
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i],
                        'title': results['metadatas'][0][i].get('title', ''),
                        'description': doc[:200] + '...' if len(doc) > 200 else doc,
                        'source_url': results['metadatas'][0][i].get('source_url', '')
                    }
                    formatted_results.append(result)
            
            logger.info(f"Found {len(formatted_results)} similar items for query")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching vector database: {e}")
            return []
    
    async def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding using Gemini API"""
        try:
            # Use Gemini embedding model
            result = genai.embed_content(
                model="models/embedding-001",
                content=text,
                task_type="retrieval_document"
            )
            return result['embedding']
            
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            # Return zero vector as fallback
            return [0.0] * 768  # Typical embedding dimension
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector collection"""
        try:
            collection_count = self.collection.count()
            return {
                'total_documents': collection_count,
                'collection_name': 'jharkhand_tourism'
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {'total_documents': 0, 'error': str(e)}
    
    async def delete_by_source(self, source_url: str) -> bool:
        """Delete all content from a specific source"""
        try:
            # Query to find documents with the source URL
            results = self.collection.get(
                where={'source_url': source_url},
                include=['ids']
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} documents from source: {source_url}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error deleting content by source: {e}")
            return False
