# RAG Pipeline Personal Chat App

A simple RAG (Retrieval-Augmented Generation) based chat application that allows users to upload PDFs and ask questions about them.

## Architecture

- **Backend**: FastAPI (Python) - Root directory
- **Frontend**: React + Vite - `client/` directory

## Features

- Upload PDF documents
- Ask questions about uploaded PDFs
- Chat interface for interactive Q&A
- Vector-based semantic search using ChromaDB
- Optional OpenAI integration for enhanced responses

## Setup

### Backend Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Set up OpenAI API key for better responses:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

4. Run the backend server:
```bash
python main.py
# Or: uvicorn main:app --reload
```

The backend will run on `http://localhost:8000`

### Frontend Setup

1. Navigate to client directory:
```bash
cd client
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

The frontend will run on `http://localhost:5173`

## API Endpoints

- `POST /upload` - Upload a PDF file
- `POST /chat` - Send a chat message/question
- `GET /documents` - List all uploaded documents
- `DELETE /documents/{document_id}` - Delete a document

## Usage

1. Start both backend and frontend servers
2. Open the frontend in your browser
3. Upload a PDF file
4. Start asking questions about the PDF content!

