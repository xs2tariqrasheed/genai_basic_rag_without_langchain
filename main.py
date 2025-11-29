from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
from pydantic import BaseModel
import os
import uuid
from pathlib import Path

from rag_pipeline import RAGPipeline
from pdf_processor import PDFProcessor

app = FastAPI(title="RAG Chat API", version="1.0.0")

# CORS middleware to allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create necessary directories
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Initialize RAG pipeline
rag_pipeline = RAGPipeline()


class ChatMessage(BaseModel):
    message: str
    document_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    document_id: str


@app.get("/")
async def root():
    return {"message": "RAG Chat API is running"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """Upload and process a PDF file"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Save uploaded file
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}.pdf"
    
    try:
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process PDF and create embeddings
        processor = PDFProcessor()
        text_chunks = processor.extract_and_chunk(file_path)
        
        # Store in vector database
        rag_pipeline.add_document(file_id, text_chunks)
        
        return JSONResponse({
            "document_id": file_id,
            "filename": file.filename,
            "chunks": len(text_chunks),
            "message": "PDF uploaded and processed successfully"
        })
    except Exception as e:
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")


@app.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """Chat with the RAG system about uploaded documents"""
    if not message.message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        # If document_id is provided, search only in that document
        # Otherwise, search across all documents
        response = rag_pipeline.query(
            question=message.message,
            document_id=message.document_id
        )
        
        return ChatResponse(
            response=response,
            document_id=message.document_id or "all"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@app.get("/documents")
async def list_documents():
    """List all uploaded documents"""
    documents = rag_pipeline.list_documents()
    return {"documents": documents}


@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document and its embeddings"""
    try:
        rag_pipeline.delete_document(document_id)
        # Also delete the PDF file
        file_path = UPLOAD_DIR / f"{document_id}.pdf"
        if file_path.exists():
            file_path.unlink()
        return {"message": f"Document {document_id} deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3001)

