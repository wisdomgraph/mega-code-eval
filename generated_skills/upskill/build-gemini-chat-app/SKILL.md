---
name: build-gemini-chat-app
description: Build a full-stack chat application with FastAPI backend and React frontend using Gemini API
---

# Build Gemini Chat Application

## Overview

This guide walks through building a real-time chat application with a FastAPI backend that interfaces with Google's Gemini API and a React frontend. The app will allow users to send messages and receive AI-generated responses.

## Architecture

- **Backend**: FastAPI server handling API requests and Gemini integration
- **Frontend**: React SPA with real-time message display
- **API**: Google Gemini for AI responses

## Backend Setup (FastAPI)

### 1. Initialize Project with uv

```bash
uv init chat-backend
cd chat-backend
uv add fastapi uvicorn google-generativeai python-dotenv
```

### 2. Create `.env` File

```
GEMINI_API_KEY=your_api_key_here
```

### 3. Implement Backend (`main.py`)

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-pro')

class Message(BaseModel):
    content: str

class ChatResponse(BaseModel):
    response: str

@app.post("/api/chat", response_model=ChatResponse)
async def chat(message: Message):
    try:
        response = model.generate_content(message.content)
        return ChatResponse(response=response.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "healthy"}
```

### 4. Run Backend

```bash
uv run uvicorn main:app --reload --port 8000
```

## Frontend Setup (React)

### 1. Create React App

```bash
npm create vite@latest chat-frontend -- --template react
cd chat-frontend
npm install
```

### 2. Implement Chat Component (`src/App.jsx`)

```jsx
import { useState } from 'react'
import './App.css'

function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)

  const sendMessage = async (e) => {
    e.preventDefault()
    if (!input.trim()) return

    const userMessage = { role: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: input })
      })

      const data = await response.json()
      const aiMessage = { role: 'assistant', content: data.response }
      setMessages(prev => [...prev, aiMessage])
    } catch (error) {
      console.error('Error:', error)
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Sorry, an error occurred.'
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="chat-container">
      <div className="messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.role}`}>
            <strong>{msg.role === 'user' ? 'You' : 'AI'}:</strong>
            <p>{msg.content}</p>
          </div>
        ))}
        {loading && <div className="message assistant">AI is typing...</div>}
      </div>
      <form onSubmit={sendMessage}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type a message..."
          disabled={loading}
        />
        <button type="submit" disabled={loading}>Send</button>
      </form>
    </div>
  )
}

export default App
```

### 3. Add Basic Styling (`src/App.css`)

```css
.chat-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.messages {
  flex: 1;
  overflow-y: auto;
  margin-bottom: 20px;
}

.message {
  margin: 10px 0;
  padding: 10px;
  border-radius: 8px;
}

.message.user {
  background: #007bff;
  color: white;
  margin-left: 20%;
}

.message.assistant {
  background: #f1f1f1;
  margin-right: 20%;
}

form {
  display: flex;
  gap: 10px;
}

input {
  flex: 1;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 4px;
}

button {
  padding: 10px 20px;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
```

### 4. Run Frontend

```bash
npm run dev
```

## Best Practices

- Store API keys in `.env` files, never in code
- Implement rate limiting on the backend to avoid API quota issues
- Add error boundaries in React for better error handling
- Consider adding message history persistence with a database
- Implement streaming responses for longer AI outputs

## Testing

1. Start backend: `cd chat-backend && uv run uvicorn main:app --reload`
2. Start frontend: `cd chat-frontend && npm run dev`
3. Visit `http://localhost:5173` and test sending messages