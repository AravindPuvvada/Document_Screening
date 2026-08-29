import React from 'react';

interface Props {
  extractedText: string | null;
}

export const OCRResult: React.FC<Props> = ({ extractedText }) => {
  return (
    <div className="card ocr-card">
      <h3>Extracted Text (OCR)</h3>
      <pre className="ocr-box">
        {extractedText || 'No text extracted yet.'}
      </pre>
    </div>
  );
};
