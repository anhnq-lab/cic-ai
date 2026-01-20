import { useState, KeyboardEvent, useRef } from 'react'
import { Send, Paperclip, Loader2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { cn } from '@/lib/utils'

interface ChatInputProps {
    onSend: (message: string) => void
    onFileUpload?: (file: File) => void
    isLoading?: boolean
    placeholder?: string
}

export function ChatInput({
    onSend,
    onFileUpload,
    isLoading = false,
    placeholder = "Ask me anything..."
}: ChatInputProps) {
    const [message, setMessage] = useState('')
    const fileInputRef = useRef<HTMLInputElement>(null)

    const handleSend = () => {
        if (message.trim() && !isLoading) {
            onSend(message.trim())
            setMessage('')
        }
    }

    const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            handleSend()
        }
    }

    const handleFileClick = () => {
        fileInputRef.current?.click()
    }

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0]
        if (file && onFileUpload) {
            onFileUpload(file)
        }
        // Reset input
        e.target.value = ''
    }

    return (
        <div className="border-t border-border bg-background p-4">
            <div className="max-w-4xl mx-auto flex items-end gap-2">
                {/* File Upload Button */}
                {onFileUpload && (
                    <>
                        <Button
                            type="button"
                            variant="ghost"
                            size="icon"
                            onClick={handleFileClick}
                            disabled={isLoading}
                            className="flex-shrink-0"
                        >
                            <Paperclip className="w-5 h-5" />
                        </Button>
                        <input
                            ref={fileInputRef}
                            type="file"
                            accept=".pdf,.docx,.txt"
                            className="hidden"
                            onChange={handleFileChange}
                        />
                    </>
                )}

                {/* Message Input */}
                <div className="flex-1 relative">
                    <Input
                        value={message}
                        onChange={(e) => setMessage(e.target.value)}
                        onKeyDown={handleKeyDown}
                        placeholder={placeholder}
                        disabled={isLoading}
                        className="pr-12 py-6 text-base resize-none"
                    />

                    {/* Character count (optional) */}
                    {message.length > 0 && (
                        <div className="absolute right-3 bottom-2 text-xs text-muted-foreground">
                            {message.length}
                        </div>
                    )}
                </div>

                {/* Send Button */}
                <Button
                    onClick={handleSend}
                    disabled={!message.trim() || isLoading}
                    size="icon"
                    className={cn(
                        "flex-shrink-0 h-12 w-12 rounded-xl transition-all",
                        message.trim() && !isLoading && "bg-primary hover:bg-primary/90 shadow-lg shadow-primary/25"
                    )}
                >
                    {isLoading ? (
                        <Loader2 className="w-5 h-5 animate-spin" />
                    ) : (
                        <Send className="w-5 h-5" />
                    )}
                </Button>
            </div>
        </div>
    )
}
