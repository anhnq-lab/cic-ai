import { useEffect, useRef } from 'react'
import { Loader2 } from 'lucide-react'
import { MessageBubble } from './MessageBubble'
import { ChatInput } from './ChatInput'
import { useChatStore, Message } from '@/store/chatStore'
import { chatApi } from '@/lib/api'

export function ChatContainer() {
    const {
        messages,
        isLoading,
        error,
        currentConversationId,
        setConversationId,
        addMessage,
        setLoading,
        setError
    } = useChatStore()

    const messagesEndRef = useRef<HTMLDivElement>(null)

    // Auto-scroll to bottom when new messages arrive
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [messages])

    const handleSendMessage = async (content: string) => {
        // Add user message immediately
        const userMessage: Message = {
            id: `temp-${Date.now()}`,
            role: 'user',
            content,
            created_at: new Date().toISOString(),
        }
        addMessage(userMessage)

        setLoading(true)
        setError(null)

        try {
            // Send to API
            const response = await chatApi.sendMessage(content, currentConversationId || undefined)

            // Update conversation ID if this was first message
            if (!currentConversationId) {
                setConversationId(response.conversation_id)
            }

            // Add assistant response
            const assistantMessage: Message = {
                id: response.message_id,
                role: 'assistant',
                content: response.response,
                created_at: new Date().toISOString(),
                metadata: {
                    model: response.model_used,
                    sources: response.sources,
                    response_time_ms: response.response_time_ms,
                }
            }
            addMessage(assistantMessage)
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Failed to send message'
            setError(errorMessage)
            console.error('Chat error:', err)
        } finally {
            setLoading(false)
        }
    }

    const handleFileUpload = async (file: File) => {
        console.log('File upload:', file.name)
        // TODO: Implement file upload to documents API
    }

    return (
        <div className="flex flex-col h-screen bg-background">
            {/* Header */}
            <div className="border-b border-border bg-card/50 backdrop-blur-sm">
                <div className="max-w-4xl mx-auto px-4 py-4">
                    <div className="flex items-center justify-between">
                        <div>
                            <h1 className="text-2xl font-bold bg-gradient-to-r from-primary to-primary/60 bg-clip-text text-transparent">
                                AI Chatbot Platform
                            </h1>
                            <p className="text-sm text-muted-foreground mt-0.5">
                                Powered by Gemini • RAG-enabled
                            </p>
                        </div>

                        {currentConversationId && (
                            <div className="text-xs text-muted-foreground font-mono">
                                {currentConversationId.slice(0, 8)}...
                            </div>
                        )}
                    </div>
                </div>
            </div>

            {/* Messages Area */}
            <div className="flex-1 overflow-y-auto scrollbar-thin">
                <div className="max-w-4xl mx-auto px-4 py-6 space-y-6">
                    {messages.length === 0 ? (
                        <div className="flex flex-col items-center justify-center h-full text-center py-12">
                            <div className="w-16 h-16 rounded-full bg-primary/10 flex items-center justify-center mb-4">
                                <span className="text-3xl">🤖</span>
                            </div>
                            <h2 className="text-xl font-semibold mb-2">
                                Start a Conversation
                            </h2>
                            <p className="text-muted-foreground max-w-md">
                                Ask me anything! I have access to your knowledge base and can provide accurate answers with source citations.
                            </p>

                            {/* Suggested prompts */}
                            <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-3 w-full max-w-2xl">
                                {[
                                    "How do I reset my password?",
                                    "What's the remote work policy?",
                                    "Tell me about employee benefits",
                                    "How do I request time off?",
                                ].map((prompt) => (
                                    <button
                                        key={prompt}
                                        onClick={() => handleSendMessage(prompt)}
                                        className="text-left p-4 rounded-lg border border-border hover:border-primary hover:bg-accent transition-all"
                                        disabled={isLoading}
                                    >
                                        <p className="text-sm">{prompt}</p>
                                    </button>
                                ))}
                            </div>
                        </div>
                    ) : (
                        <>
                            {messages.map((message) => (
                                <MessageBubble
                                    key={message.id}
                                    role={message.role}
                                    content={message.content}
                                    createdAt={message.created_at}
                                    metadata={message.metadata}
                                />
                            ))}

                            {isLoading && (
                                <div className="flex items-center gap-2 text-muted-foreground">
                                    <Loader2 className="w-4 h-4 animate-spin" />
                                    <span className="text-sm">Thinking...</span>
                                </div>
                            )}

                            <div ref={messagesEndRef} />
                        </>
                    )}
                </div>
            </div>

            {/* Error Banner */}
            {error && (
                <div className="border-t border-destructive/50 bg-destructive/10 px-4 py-2">
                    <div className="max-w-4xl mx-auto text-sm text-destructive">
                        ⚠️ {error}
                    </div>
                </div>
            )}

            {/* Input Area */}
            <ChatInput
                onSend={handleSendMessage}
                onFileUpload={handleFileUpload}
                isLoading={isLoading}
            />
        </div>
    )
}
