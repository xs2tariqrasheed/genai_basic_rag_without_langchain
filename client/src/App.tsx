import { useState } from 'react';
import PDFUpload from './components/PDFUpload';
import ChatInterface from './components/ChatInterface';
import DocumentSelector from './components/DocumentSelector';
import { UploadResponse } from './services/api';
import './App.css';

function App() {
  const [currentDocumentId, setCurrentDocumentId] = useState<string | undefined>();
  const [uploadSuccess, setUploadSuccess] = useState<string | null>(null);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleUploadSuccess = (response: UploadResponse) => {
    setCurrentDocumentId(response.document_id);
    setUploadSuccess(`PDF "${response.filename}" uploaded successfully! ${response.chunks} chunks processed.`);
    setTimeout(() => setUploadSuccess(null), 5000);
    // Trigger refresh of document list
    setRefreshTrigger(prev => prev + 1);
  };

  const handleDocumentSelect = (documentId: string | undefined) => {
    setCurrentDocumentId(documentId);
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>📚 RAG Chat App</h1>
        <p>Select a document or upload a new PDF and ask questions!</p>
      </header>
      
      <main className="app-main">
        <DocumentSelector 
          key={refreshTrigger}
          selectedDocumentId={currentDocumentId}
          onDocumentSelect={handleDocumentSelect}
          refreshKey={refreshTrigger}
        />
        
        <PDFUpload onUploadSuccess={handleUploadSuccess} />
        
        {uploadSuccess && (
          <div className="success-message">
            {uploadSuccess}
          </div>
        )}
        
        <ChatInterface documentId={currentDocumentId} />
      </main>
    </div>
  );
}

export default App;
