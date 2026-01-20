import { create } from 'zustand'

export interface Message {
    id: string
    role: 'user' | 'assistant'
    content: string
    created_at: string
    metadata?: {
        model?: string
        sources?: Array<{
            chunk_id: string
            document_title: string
            score: number
        }>
        response_time_ms?: number
    }
}

export interface Conversation {
    id: string
    created_at: string
    updated_at: string
    user_id: string
    channel: string
    use_case?: string
}

interface ChatStore {
    currentConversationId: string | null
    messages: Message[]
    isLoading: boolean
    error: string | null

    setConversationId: (id: string | null) => void
    addMessage: (message: Message) => void
    clearMessages: () => void
    setLoading: (loading: boolean) => void
    setError: (error: string | null) => void
}

export const useChatStore = create<ChatStore>((set) => ({
    currentConversationId: null,
    messages: [],
    isLoading: false,
    error: null,

    setConversationId: (id) => set({ currentConversationId: id }),

    addMessage: (message) => set((state) => ({
        messages: [...state.messages, message]
    })),

    clearMessages: () => set({ messages: [] }),

    setLoading: (loading) => set({ isLoading: loading }),

    setError: (error) => set({ error }),
}))
