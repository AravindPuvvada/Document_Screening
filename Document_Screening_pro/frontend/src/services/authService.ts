import api from './api';

export interface UserProfile {
  username: string;
  email: string;
  is_superuser: boolean;
}

export interface AuthResponse {
  token: string;
  username: string;
  email: string;
  is_superuser: boolean;
}

export const superAdminLogin = async (username: string, password: string): Promise<AuthResponse> => {
  const response = await api.post<AuthResponse>('/auth/login/', { username, password });
  return response.data;
};

export const superAdminLogout = async (): Promise<void> => {
  try {
    await api.post('/auth/logout/');
  } catch (err) {
    console.error('Logout error:', err);
  } finally {
    localStorage.removeItem('superadmin_token');
    localStorage.removeItem('superadmin_user');
  }
};

export const getSuperAdminProfile = async (): Promise<UserProfile> => {
  const response = await api.get<UserProfile>('/auth/me/');
  return response.data;
};
