import api from './api';

export interface DocumentRecord {
  id: number;
  document_name: string;
  document_type: string;
  file: string;
  extracted_text: string | null;
  risk_score: number;
  status: 'PENDING' | 'VERIFIED' | 'SUSPICIOUS' | 'REJECTED';
  verification_details: Record<string, any>;
  created_at: string;
  updated_at: string;
}

export const getDocuments = async (): Promise<DocumentRecord[]> => {
  const response = await api.get<DocumentRecord[]>('/documents/');
  return response.data;
};

export const getDocumentById = async (id: number): Promise<DocumentRecord> => {
  const response = await api.get<DocumentRecord>(`/documents/${id}/`);
  return response.data;
};

export const uploadDocument = async (formData: FormData): Promise<DocumentRecord> => {
  const response = await api.post<DocumentRecord>('/documents/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const processDocument = async (id: number): Promise<DocumentRecord> => {
  const response = await api.post<DocumentRecord>(`/documents/${id}/process/`);
  return response.data;
};
