import axios, { AxiosInstance } from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class APIClient {
    private client: AxiosInstance;

    constructor() {
        this.client = axios.create({
            baseURL: API_URL,
            headers: {
                'Content-Type': 'application/json',
            },
            timeout: 30000, // 30 seconds
        });

        // Request interceptor
        this.client.interceptors.request.use(
            (config) => {
                // Add auth token if available
                const token = localStorage.getItem('token');
                if (token) {
                    config.headers.Authorization = `Bearer ${token}`;
                }
                return config;
            },
            (error) => Promise.reject(error)
        );

        // Response interceptor
        this.client.interceptors.response.use(
            (response) => response,
            (error) => {
                // Handle errors globally
                if (error.response?.status === 401) {
                    // Handle unauthorized
                    localStorage.removeItem('token');
                }
                return Promise.reject(error);
            }
        );
    }

    // Health check
    async healthCheck() {
        return this.client.get('/health');
    }

    // Chat API
    async sendMessage(conversationId: string, message: string) {
        return this.client.post('/api/v1/chat/messages', {
            conversation_id: conversationId,
            content: message,
        });
    }

    async createConversation(channel: string, useCase: string) {
        return this.client.post('/api/v1/chat/conversations', {
            channel,
            use_case: useCase,
        });
    }

    async getConversation(conversationId: string) {
        return this.client.get(`/api/v1/chat/conversations/${conversationId}`);
    }

    // Documents API
    async uploadDocument(file: File, knowledgeBaseId: string) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('knowledge_base_id', knowledgeBaseId);

        return this.client.post('/api/v1/documents/upload', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
    }

    async listDocuments(knowledgeBaseId?: string) {
        const params = knowledgeBaseId ? { knowledge_base_id: knowledgeBaseId } : {};
        return this.client.get('/api/v1/documents', { params });
    }

    async deleteDocument(documentId: string) {
        return this.client.delete(`/api/v1/documents/${documentId}`);
    }

    // Admin API
    async getAnalytics() {
        return this.client.get('/api/v1/admin/analytics');
    }

    async listConversations() {
        return this.client.get('/api/v1/admin/conversations');
    }
}

export const apiClient = new APIClient();
