import React, { useState } from 'react';
import { uploadDocument, processDocument } from '../services/documentService';
import { useApp } from '../context/AppContext';
import { useNavigate } from 'react-router-dom';

export const DocumentUpload: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [docName, setDocName] = useState<string>('');
  const [docType, setDocType] = useState<string>('PASSPORT');
  const { setCurrentDocument, setLoading, loading } = useApp();
  const navigate = useNavigate();

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      setFile(selectedFile);
      if (!docName) {
        setDocName(selectedFile.name);
      }
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    try {
      setLoading(true);
      const formData = new FormData();
      formData.append('file', file);
      formData.append('document_name', docName || file.name);
      formData.append('document_type', docType);

      const createdDoc = await uploadDocument(formData);
      const processedDoc = await processDocument(createdDoc.id);

      setCurrentDocument(processedDoc);
      navigate(`/results/${processedDoc.id}`);
    } catch (err) {
      console.error('Error uploading document:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className="upload-form" onSubmit={handleSubmit}>
      <h2>Upload Document for AI Screening</h2>
      <div className="form-group">
        <label>Document Title</label>
        <input
          type="text"
          value={docName}
          onChange={(e) => setDocName(e.target.value)}
          placeholder="e.g. Passport - John Doe"
        />
      </div>
      <div className="form-group">
        <label>Document Type</label>
        <select value={docType} onChange={(e) => setDocType(e.target.value)}>
          <option value="PASSPORT">Passport</option>
          <option value="DRIVERS_LICENSE">Driver's License</option>
          <option value="NATIONAL_ID">National ID</option>
          <option value="OTHER">Other</option>
        </select>
      </div>
      <div className="form-group">
        <label>Select File (Image/PDF)</label>
        <input type="file" onChange={handleFileChange} accept="image/*,application/pdf" required />
      </div>
      <button type="submit" className="btn-primary" disabled={loading || !file}>
        {loading ? 'Processing Document...' : 'Upload & Analyze'}
      </button>
    </form>
  );
};
