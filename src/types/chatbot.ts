export type Message = {
    id: string;
    role: 'user' | 'assistant' | 'system';
    content: string;
    metadata?: {
        sources?: Array<{
            chunk_id: string;
            document_title: string;
            relevance_score: number;
        }>;
        model_used?: string;
        tokens?: number;
    };
    created_at: string;
};

export type Conversation = {
    id: string;
    user_id: string;
    channel: 'web' | 'telegram';
    use_case: 'customer_support' | 'hr' | 'it_support' | 'sales';
    metadata?: Record<string, any>;
    created_at: string;
    updated_at: string;
};

export type Document = {
    id: string;
    knowledge_base_id: string;
    uploaded_by: string;
    title: string;
    file_type: string;
    storage_path: string;
    status: 'pending' | 'processing' | 'completed' | 'failed';
    error_message?: string;
    created_at: string;
    updated_at: string;
};

export type KnowledgeBase = {
    id: string;
    name: string;
    description: string;
    config: Record<string, any>;
    created_at: string;
    updated_at: string;
};
