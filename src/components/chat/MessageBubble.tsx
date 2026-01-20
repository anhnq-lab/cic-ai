import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Bot, User, Clock, Zap, Book } from 'lucide-react'
import { cn, formatTimestamp } from '@/lib/utils'

interface Source {
    chunk_id: string
    document_title: string
    score: number
}

interface MessageBubbleProps {
    role: 'user' | 'assistant'
    content: string
    createdAt?: string
    metadata?: {
        model?: string
        sources?: Source[]
        response_time_ms?: number
    }
}

export function MessageBubble({ role, content, createdAt, metadata }: MessageBubbleProps) {
    const isUser = role === 'user'

    return (
        <div className={cn(
            "flex gap-3 animate-fade-in",
            isUser ? "flex-row-reverse" : "flex-row"
        )}>
            {/* Avatar */}
            <div className={cn(
                "flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center",
                isUser ? "bg-primary" : "bg-secondary"
            )}>
                {isUser ? (
                    <User className="w-4 h-4 text-primary-foreground" />
                ) : (
                    <Bot className="w-4 h-4 text-secondary-foreground" />
                )}
            </div>

            {/* Message Content */}
            <div className={cn(
                "flex flex-col max-w-[80%] gap-1",
                isUser ? "items-end" : "items-start"
            )}>
                {/* Message Bubble */}
                <div className={cn(
                    "rounded-2xl px-4 py-2.5 shadow-sm",
                    isUser
                        ? "bg-primary text-primary-foreground"
                        : "bg-card border border-border"
                )}>
                    {isUser ? (
                        <p className="text-sm whitespace-pre-wrap">{content}</p>
                    ) : (
                        <div className="prose prose-sm dark:prose-invert max-w-none">
                            <ReactMarkdown remarkPlugins={[remarkGfm]}>
                                {content}
                            </ReactMarkdown>
                        </div>
                    )}
                </div>

                {/* Metadata Footer */}
                {!isUser && metadata && (
                    <div className="flex items-center gap-2 text-xs text-muted-foreground px-2">
                        {metadata.model && (
                            <div className="flex items-center gap-1">
                                <Zap className="w-3 h-3" />
                                <span>{metadata.model.includes('pro') ? 'Pro' : 'Flash'}</span>
                            </div>
                        )}

                        {metadata.response_time_ms && (
                            <div className="flex items-center gap-1">
                                <Clock className="w-3 h-3" />
                                <span>{Math.round(metadata.response_time_ms)}ms</span>
                            </div>
                        )}

                        {metadata.sources && metadata.sources.length > 0 && (
                            <div className="flex items-center gap-1">
                                <Book className="w-3 h-3" />
                                <span>{metadata.sources.length} sources</span>
                            </div>
                        )}

                        {createdAt && (
                            <span className="ml-auto">{formatTimestamp(createdAt)}</span>
                        )}
                    </div>
                )}

                {/* Sources */}
                {!isUser && metadata?.sources && metadata.sources.length > 0 && (
                    <div className="mt-1 px-2">
                        <div className="text-xs text-muted-foreground space-y-1">
                            <div className="font-medium">Sources:</div>
                            {metadata.sources.slice(0, 3).map((source, idx) => (
                                <div key={source.chunk_id} className="flex items-center gap-2">
                                    <span className="font-mono bg-muted px-1.5 py-0.5 rounded">
                                        [{idx + 1}]
                                    </span>
                                    <span className="truncate">{source.document_title}</span>
                                    <span className="text-muted-foreground/60">
                                        ({Math.round(source.score * 100)}%)
                                    </span>
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    )
}
