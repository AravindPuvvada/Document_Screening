import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getDocumentById, DocumentRecord } from '../services/documentService';
import { DocumentPreview } from '../components/DocumentPreview';
import { OCRResult } from '../components/OCRResult';
import { VerificationResult } from '../components/VerificationResult';
import { RiskScore } from '../components/RiskScore';
import { ArrowLeft } from 'lucide-react';

export const ResultPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [doc, setDoc] = useState<DocumentRecord | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    if (id) {
      getDocumentById(Number(id))
        .then((data) => setDoc(data))
        .catch((err) => console.error(err))
        .finally(() => setLoading(false));
    }
  }, [id]);

  if (loading) return <div className="page"><p>Loading verification analysis...</p></div>;
  if (!doc) return <div className="page"><p>Document not found.</p></div>;

  return (
    <div className="page result-page">
      <Link to="/" className="btn-back"><ArrowLeft className="icon-sm" /> Back to Dashboard</Link>
      <h2>Screening Results: {doc.document_name}</h2>

      <div className="results-grid">
        <DocumentPreview document={doc} />
        <RiskScore score={doc.risk_score} />
        <VerificationResult status={doc.status} details={doc.verification_details} />
        <OCRResult extractedText={doc.extracted_text} />
      </div>
    </div>
  );
};
