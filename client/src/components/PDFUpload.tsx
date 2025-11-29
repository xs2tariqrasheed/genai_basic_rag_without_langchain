import { useState } from 'react';
import { api, UploadResponse } from '../services/api';
import './PDFUpload.css';

interface PDFUploadProps {
  onUploadSuccess: (response: UploadResponse) => void;
}

export default function PDFUpload({ onUploadSuccess }: PDFUploadProps) {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      if (selectedFile.type !== 'application/pdf') {
        setError('Please select a PDF file');
        return;
      }
      setFile(selectedFile);
      setError(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file first');
      return;
    }

    setUploading(true);
    setError(null);

    try {
      const response = await api.uploadPDF(file);
      onUploadSuccess(response);
      setFile(null);
      // Reset file input
      const fileInput = document.getElementById('pdf-input') as HTMLInputElement;
      if (fileInput) {
        fileInput.value = '';
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to upload PDF');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="pdf-upload">
      <h2>Upload PDF Document</h2>
      <div className="upload-container">
        <input
          id="pdf-input"
          type="file"
          accept=".pdf"
          onChange={handleFileChange}
          disabled={uploading}
          className="file-input"
        />
        <button
          onClick={handleUpload}
          disabled={!file || uploading}
          className="upload-button"
        >
          {uploading ? 'Uploading...' : 'Upload PDF'}
        </button>
      </div>
      {file && (
        <p className="file-name">Selected: {file.name}</p>
      )}
      {error && (
        <p className="error-message">{error}</p>
      )}
    </div>
  );
}

