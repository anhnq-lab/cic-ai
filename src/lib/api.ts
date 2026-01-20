import axios, { AxiosInstance } from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

class ChatbotAPI {
    private instance: AxiosInstance

    constructor() {
        this.instance = axios.create({
            baseURL: `${API_URL}/api/v1`,
            headers: {
                'Content-Type': 'application/json',
            },
            timeout: 30000,
        })
    }

    // Chat endpoints
    async sendMessage(message: string, conversationId?: string) {
        const response = await this.instance.post('/chat', {
            message,
            conversation_id: conversationId,
            use_rag: true,
            max_context_chunks: 5
        })
        return response.data
    }

    // Conversations
    async createConversation(channel = 'web', useCase = 'customer_support') {
        const response = await this.instance.post('/conversations', {
            channel,
            use_case: useCase,
        })
        return response.data
    }

    async getConversation(conversationId: string) {
        const response = await this.instance.get(`/conversations/${conversationId}`)
        return response.data
    }

    // Documents
    async uploadDocument(file: File, knowledgeBaseId: string) {
        const formData = new FormData()
        formData.append('file', file)
        formData.append('knowledge_base_id', knowledgeBaseId)

        const response = await this.instance.post('/documents/upload', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        })
        return response.data
    }

    async listDocuments(knowledgeBaseId?: string) {
        const params = knowledgeBaseId ? { knowledge_base_id: knowledgeBaseId } : {}
        const response = await this.instance.get('/documents', { params })
        return response.data
    }
}

export const chatApi = new ChatbotAPI()
