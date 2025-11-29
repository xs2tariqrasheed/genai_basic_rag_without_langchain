import os
from typing import List, Optional
import chromadb
from sentence_transformers import SentenceTransformer
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

load_dotenv()


class RAGPipeline:
    """RAG pipeline for document retrieval and generation"""
    
    def __init__(self):
        # Initialize embedding model (using local model for free usage)
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize ChromaDB for vector storage (new API)
        self.client = chromadb.PersistentClient(path="./chroma_db")
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Initialize LLM (use OpenAI if API key is set, otherwise use a simple fallback)
        self.llm = None
        if os.getenv("OPENAI_API_KEY"):
            try:
                self.llm = ChatOpenAI(
                    model="gpt-3.5-turbo",
                    temperature=0.7,
                )
            except Exception as e:
                print(f"Warning: Could not initialize OpenAI LLM: {e}")
                self.llm = None
    
    def add_document(self, document_id: str, chunks: List[str]):
        """Add document chunks to vector database"""
        # Generate embeddings
        embeddings = self.embedding_model.encode(chunks).tolist()
        
        # Create IDs for each chunk
        chunk_ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]
        
        # Store in ChromaDB
        self.collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=[{"document_id": document_id} for _ in chunks]
        )
    
    def query(self, question: str, document_id: Optional[str] = None, top_k: int = 3) -> str:
        """Query the RAG system"""
        # Generate query embedding
        query_embedding = self.embedding_model.encode([question]).tolist()[0]
        
        # Build query filter
        where_filter = None
        if document_id:
            where_filter = {"document_id": document_id}
        
        # Retrieve relevant chunks
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_filter
        )
        
        # Extract retrieved documents
        retrieved_docs = results['documents'][0] if results['documents'] else []
        
        if not retrieved_docs:
            return "I couldn't find any relevant information in the uploaded documents. Please make sure you've uploaded a PDF and try asking a different question."
        
        # Build context from retrieved chunks
        context = "\n\n".join(retrieved_docs)
        
        # Generate response using LLM
        if self.llm:
            # Use OpenAI if available
            messages = [
                SystemMessage(content="""You are a helpful assistant that answers questions based on the provided context from PDF documents. 
                Use only the information from the context to answer questions. If the context doesn't contain enough information, 
                say so. Be concise and accurate."""),
                HumanMessage(content=f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer:")
            ]
            response = self.llm.invoke(messages)
            return response.content
        else:
            # Fallback: return context-based response
            return f"""Based on the document(s), here's what I found:

{context}

---

Note: For more detailed answers, please set your OPENAI_API_KEY environment variable to use GPT-3.5-turbo."""
    
    def list_documents(self) -> List[str]:
        """List all unique document IDs"""
        # Get all metadatas to extract unique document IDs
        all_data = self.collection.get()
        if not all_data['metadatas']:
            return []
        
        document_ids = set()
        for metadata in all_data['metadatas']:
            if metadata and 'document_id' in metadata:
                document_ids.add(metadata['document_id'])
        
        return list(document_ids)
    
    def delete_document(self, document_id: str):
        """Delete all chunks for a specific document"""
        # Get all chunks for this document
        all_data = self.collection.get(
            where={"document_id": document_id}
        )
        
        if all_data['ids']:
            # Delete chunks
            self.collection.delete(ids=all_data['ids'])

