import React from 'react';
import { DocumentRecord } from '../services/documentService';

interface Props {
  document: DocumentRecord;
}

export const DocumentPreview: React.FC<Props> = ({ document }) => {
  return (
    <div className="card preview-card">
      <h3>Document Preview</h3>
      <div className="preview-container">
        {document.file ? (
          <img src={document.file} alt={document.document_name} className="preview-img" />
        ) : (
          <div className="placeholder-img">No Image Available</div>
        )}
      </div>
      <p><strong>Name:</strong> {document.document_name}</p>
      <p><strong>Type:</strong> {document.document_type}</p>
    </div>
  );
};
