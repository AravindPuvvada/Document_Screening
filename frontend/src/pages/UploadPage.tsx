import React from 'react';
import { DocumentUpload } from '../components/DocumentUpload';

export const UploadPage: React.FC = () => {
  return (
    <div className="page upload-page">
      <div className="container">
        <DocumentUpload />
      </div>
    </div>
  );
};
