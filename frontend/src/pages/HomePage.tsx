import React, { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getDocuments, DocumentRecord } from '../services/documentService';
import { useApp } from '../context/AppContext';
import { FileText, Upload } from 'lucide-react';

export const HomePage: React.FC = () => {
  const { documents, setDocuments, setLoading, loading } = useApp();

  useEffect(() => {
    const fetchDocs = async () => {
      try {
        setLoading(true);
        const data = await getDocuments();
        setDocuments(data);
      } catch (err) {
        console.error('Error loading documents:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchDocs();
  }, []);

  return (
    <div className="page home-page">
      <header className="hero-section">
        <h1>AI-Based Fake Identity & Document Screening</h1>
        <p>Automated verification, OCR extraction, and fraud risk analysis for IDs and passports.</p>
        <Link to="/upload" className="btn-primary">
          <Upload className="icon-sm" /> Start New Screening
        </Link>
      </header>

      <section className="documents-section">
        <h2>Recent Screened Documents</h2>
        {loading ? (
          <p>Loading records...</p>
        ) : documents.length === 0 ? (
          <p>No documents screened yet. Click upload to get started!</p>
        ) : (
          <div className="grid">
            {documents.map((doc: DocumentRecord) => (
              <div key={doc.id} className="card doc-card">
                <div className="doc-header">
                  <FileText className="icon" />
                  <h4>{doc.document_name}</h4>
                </div>
                <p>Type: {doc.document_type}</p>
                <div className="doc-footer">
                  <span className={`badge ${doc.status.toLowerCase()}`}>{doc.status}</span>
                  <Link to={`/results/${doc.id}`} className="btn-secondary">View Details</Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
