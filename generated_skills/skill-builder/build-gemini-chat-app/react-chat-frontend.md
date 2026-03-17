# React Chat Frontend Patterns

## Types (src/types/chat.ts)

```typescript
export interface Message {
  id: string;
  role: "user" | "model";
  content: string;
}
```

## Chat Hook (src/hooks/useChat.ts)

```typescript
import { useState, useCallback, useRef } from "react";
import type { Message } from "../types/chat";

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  const sendMessage = useCallback(async (content: string) => {
    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content,
    };

    const updatedMessages = [...messages, userMessage];
    setMessages(updatedMessages);
    setIsStreaming(true);

    const assistantMessage: Message = {
      id: crypto.randomUUID(),
      role: "model",
      content: "",
    };

    setMessages([...updatedMessages, assistantMessage]);

    try {
      abortRef.current = new AbortController();

      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          messages: updatedMessages.map(({ role, content }) => ({
            role,
            content,
          })),
        }),
        signal: abortRef.current.signal,
      });

      if (!response.ok) throw new Error("Chat request failed");

      const reader = response.body!.getReader();
      const decoder = new TextDecoder();
      let accumulated = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const text = decoder.decode(value, { stream: true });
        const lines = text.split("\n");

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            const data = line.slice(6);
            if (data === "[DONE]") break;
            accumulated += data;

            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === assistantMessage.id
                  ? { ...msg, content: accumulated }
                  : msg
              )
            );
          }
        }
      }
    } catch (error) {
      if ((error as Error).name !== "AbortError") {
        console.error("Chat error:", error);
      }
    } finally {
      setIsStreaming(false);
      abortRef.current = null;
    }
  }, [messages]);

  const stopStreaming = useCallback(() => {
    abortRef.current?.abort();
  }, []);

  const clearMessages = useCallback(() => {
    setMessages([]);
  }, []);

  return { messages, isStreaming, sendMessage, stopStreaming, clearMessages };
}
```

## Components

### ChatWindow (src/components/ChatWindow.tsx)

```tsx
import { MessageList } from "./MessageList";
import { ChatInput } from "./ChatInput";
import { useChat } from "../hooks/useChat";
import "../styles/chat.css";

export function ChatWindow() {
  const { messages, isStreaming, sendMessage, stopStreaming, clearMessages } =
    useChat();

  return (
    <div className="chat-window">
      <div className="chat-header">
        <h1>Gemini Chat</h1>
        <button onClick={clearMessages} className="clear-btn">
          Clear
        </button>
      </div>
      <MessageList messages={messages} isStreaming={isStreaming} />
      <ChatInput
        onSend={sendMessage}
        onStop={stopStreaming}
        isStreaming={isStreaming}
      />
    </div>
  );
}
```

### MessageList (src/components/MessageList.tsx)

```tsx
import { useEffect, useRef } from "react";
import { MessageBubble } from "./MessageBubble";
import type { Message } from "../types/chat";

interface Props {
  messages: Message[];
  isStreaming: boolean;
}

export function MessageList({ messages, isStreaming }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className="message-list">
      {messages.length === 0 && (
        <div className="empty-state">
          <p>Send a message to start chatting with Gemini</p>
        </div>
      )}
      {messages.map((msg) => (
        <MessageBubble key={msg.id} message={msg} />
      ))}
      {isStreaming && <div className="typing-indicator">Gemini is typing...</div>}
      <div ref={bottomRef} />
    </div>
  );
}
```

### MessageBubble (src/components/MessageBubble.tsx)

```tsx
import type { Message } from "../types/chat";

interface Props {
  message: Message;
}

export function MessageBubble({ message }: Props) {
  return (
    <div className={`message-bubble ${message.role}`}>
      <div className="message-content">{message.content}</div>
    </div>
  );
}
```

### ChatInput (src/components/ChatInput.tsx)

```tsx
import { useState, type KeyboardEvent } from "react";

interface Props {
  onSend: (content: string) => void;
  onStop: () => void;
  isStreaming: boolean;
}

export function ChatInput({ onSend, onStop, isStreaming }: Props) {
  const [input, setInput] = useState("");

  const handleSend = () => {
    const trimmed = input.trim();
    if (!trimmed || isStreaming) return;
    onSend(trimmed);
    setInput("");
  };

  const handleKeyDown = (e: KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-input">
      <textarea
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Type a message..."
        rows={1}
      />
      {isStreaming ? (
        <button onClick={onStop} className="stop-btn">Stop</button>
      ) : (
        <button onClick={handleSend} disabled={!input.trim()} className="send-btn">
          Send
        </button>
      )}
    </div>
  );
}
```

## Styles (src/styles/chat.css)

```css
.chat-window {
  display: flex;
  flex-direction: column;
  height: 100vh;
  max-width: 800px;
  margin: 0 auto;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.5rem;
  border-bottom: 1px solid #e0e0e0;
}

.chat-header h1 {
  margin: 0;
  font-size: 1.25rem;
}

.clear-btn {
  background: none;
  border: 1px solid #ccc;
  border-radius: 6px;
  padding: 0.4rem 0.8rem;
  cursor: pointer;
  font-size: 0.85rem;
}

.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 1rem 1.5rem;
}

.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #888;
}

.message-bubble {
  margin-bottom: 1rem;
  max-width: 80%;
}

.message-bubble.user {
  margin-left: auto;
}

.message-bubble.user .message-content {
  background: #007aff;
  color: white;
  border-radius: 18px 18px 4px 18px;
  padding: 0.75rem 1rem;
}

.message-bubble.model .message-content {
  background: #f0f0f0;
  color: #222;
  border-radius: 18px 18px 18px 4px;
  padding: 0.75rem 1rem;
}

.typing-indicator {
  color: #888;
  font-size: 0.85rem;
  padding: 0.5rem 0;
}

.chat-input {
  display: flex;
  gap: 0.5rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid #e0e0e0;
}

.chat-input textarea {
  flex: 1;
  resize: none;
  border: 1px solid #ccc;
  border-radius: 12px;
  padding: 0.75rem 1rem;
  font-size: 1rem;
  font-family: inherit;
  outline: none;
}

.chat-input textarea:focus {
  border-color: #007aff;
}

.send-btn, .stop-btn {
  border: none;
  border-radius: 12px;
  padding: 0.75rem 1.25rem;
  font-size: 1rem;
  cursor: pointer;
  font-weight: 500;
}

.send-btn {
  background: #007aff;
  color: white;
}

.send-btn:disabled {
  background: #b0d4ff;
  cursor: default;
}

.stop-btn {
  background: #ff3b30;
  color: white;
}
```

## App Entry (src/App.tsx)

```tsx
import { ChatWindow } from "./components/ChatWindow";

function App() {
  return <ChatWindow />;
}

export default App;
```
