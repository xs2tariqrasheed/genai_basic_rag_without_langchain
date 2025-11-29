import { useState, useEffect } from 'react';
import { api } from '../services/api';
import './DocumentSelector.css';

interface DocumentSelectorProps {
  selectedDocumentId: string | undefined;
  onDocumentSelect: (documentId: string | undefined) => void;
  refreshKey?: number;
}

export default function DocumentSelector({ 
  selectedDocumentId, 
  onDocumentSelect,
  refreshKey
}: DocumentSelectorProps) {
  const [documents, setDocuments] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDocuments = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.listDocuments();
      setDocuments(response.documents);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch documents');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, [refreshKey]);

  const handleSelect = (documentId: string) => {
    if (selectedDocumentId === documentId) {
      // Deselect if clicking the same document
      onDocumentSelect(undefined);
    } else {
      onDocumentSelect(documentId);
    }
  };

  if (loading) {
    return (
      <div className="document-selector">
        <h2>Available Documents</h2>
        <p className="loading">Loading documents...</p>
      </div>
    );
  }

  return (
    <div className="document-selector">
      <div className="selector-header">
        <h2>Select a Document</h2>
        <button onClick={fetchDocuments} className="refresh-button" title="Refresh list">
          🔄
        </button>
      </div>
      
      {error && (
        <p className="error-message">{error}</p>
      )}

      {documents.length === 0 ? (
        <p className="empty-state">No documents available. Upload a PDF to get started!</p>
      ) : (
        <div className="documents-list">
          {documents.map((docId) => (
            <div
              key={docId}
              className={`document-item ${selectedDocumentId === docId ? 'selected' : ''}`}
              onClick={() => handleSelect(docId)}
            >
              <span className="document-id">{docId}</span>
              {selectedDocumentId === docId && (
                <span className="selected-indicator">✓ Selected</span>
              )}
            </div>
          ))}
        </div>
      )}

      {selectedDocumentId && (
        <div className="selected-info">
          <p>Selected document: <strong>{selectedDocumentId}</strong></p>
          <p className="info-text">You can now ask questions about this document!</p>
        </div>
      )}
    </div>
  );
}

