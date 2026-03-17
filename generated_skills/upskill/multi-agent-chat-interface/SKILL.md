---
name: multi-agent-chat-interface
description: Implement multiple AI agents with different system prompts in a React + FastAPI chat application
---

# Multi-Agent Chat Interface

## Overview

This guide shows how to add multiple specialized AI agents (General, Nutrition, Weekend Planner, and Food Suggester) to a React + FastAPI chat app, each with unique system prompts that users can switch between.

## Architecture

**Backend**: FastAPI manages agent configurations and routes requests to Gemini with appropriate system prompts.  
**Frontend**: React displays agents in a sidebar and maintains separate conversation histories per agent.

## Backend Implementation

### Define Agent Configurations

```python
# agents.py
from typing import Dict

AGENTS: Dict[str, dict] = {
    "general": {
        "name": "General Assistant",
        "system_prompt": "You are a helpful, friendly AI assistant.",
        "icon": "💬"
    },
    "nutritionist": {
        "name": "Nutritionist",
        "system_prompt": "You are a certified nutritionist specializing in meal planning and dietary advice. Provide evidence-based nutrition guidance.",
        "icon": "🥗"
    },
    "code_helper": {
        "name": "Code Helper",
        "system_prompt": "You are an expert programming assistant. Help users debug code, explain concepts, and suggest best practices.",
        "icon": "💻"
    }
}
```

### FastAPI Endpoint

```python
# main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import google.generativeai as genai
from agents import AGENTS

app = FastAPI()
genai.configure(api_key="YOUR_API_KEY")

class ChatRequest(BaseModel):
    agent_id: str
    message: str
    conversation_history: list[dict] = []

@app.get("/agents")
async def get_agents():
    """Return available agents."""
    return {"agents": AGENTS}

@app.post("/chat")
async def chat(request: ChatRequest):
    """Send message to specified agent."""
    if request.agent_id not in AGENTS:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    agent = AGENTS[request.agent_id]
    model = genai.GenerativeModel('gemini-pro')
    
    # Build conversation with system prompt
    messages = [{"role": "user", "parts": [agent["system_prompt"]]}]
    messages.extend(request.conversation_history)
    messages.append({"role": "user", "parts": [request.message]})
    
    chat = model.start_chat(history=messages[:-1])
    response = chat.send_message(request.message)
    
    return {
        "response": response.text,
        "agent_id": request.agent_id
    }
```

## Frontend Implementation

### Agent Context & State

```typescript
// AgentContext.tsx
import React, { createContext, useState, useContext } from 'react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface AgentState {
  [agentId: string]: Message[];
}

const AgentContext = createContext(null);

export const AgentProvider: React.FC = ({ children }) => {
  const [currentAgent, setCurrentAgent] = useState('general');
  const [conversations, setConversations] = useState<AgentState>({});
  
  const addMessage = (agentId: string, message: Message) => {
    setConversations(prev => ({
      ...prev,
      [agentId]: [...(prev[agentId] || []), message]
    }));
  };
  
  return (
    <AgentContext.Provider value={{
      currentAgent,
      setCurrentAgent,
      conversations,
      addMessage
    }}>
      {children}
    </AgentContext.Provider>
  );
};

export const useAgent = () => useContext(AgentContext);
```

### Sidebar Component

```typescript
// AgentSidebar.tsx
import React, { useEffect, useState } from 'react';
import { useAgent } from './AgentContext';

export const AgentSidebar: React.FC = () => {
  const { currentAgent, setCurrentAgent } = useAgent();
  const [agents, setAgents] = useState([]);
  
  useEffect(() => {
    fetch('/agents')
      .then(res => res.json())
      .then(data => setAgents(Object.entries(data.agents)));
  }, []);
  
  return (
    <div className="sidebar">
      <h3>AI Agents</h3>
      {agents.map(([id, agent]) => (
        <button
          key={id}
          className={currentAgent === id ? 'active' : ''}
          onClick={() => setCurrentAgent(id)}
        >
          <span className="icon">{agent.icon}</span>
          <span className="name">{agent.name}</span>
        </button>
      ))}
    </div>
  );
};
```

### Chat Component

```typescript
// Chat.tsx
import React, { useState } from 'react';
import { useAgent } from './AgentContext';

export const Chat: React.FC = () => {
  const { currentAgent, conversations, addMessage } = useAgent();
  const [input, setInput] = useState('');
  const messages = conversations[currentAgent] || [];
  
  const sendMessage = async () => {
    const userMessage = { role: 'user', content: input };
    addMessage(currentAgent, userMessage);
    
    const response = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        agent_id: currentAgent,
        message: input,
        conversation_history: messages
      })
    });
    
    const data = await response.json();
    addMessage(currentAgent, { role: 'assistant', content: data.response });
    setInput('');
  };
  
  return (
    <div className="chat">
      <div className="messages">
        {messages.map((msg, i) => (
          <div key={i} className={msg.role}>{msg.content}</div>
        ))}
      </div>
      <input
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
      />
    </div>
  );
};
```

## Key Considerations

1. **Conversation Isolation**: Each agent maintains its own conversation history.  
2. **System Prompt Injection**: Backend prepends the system prompt to each request.  
3. **State Persistence**: Consider using localStorage to save conversations across sessions.  
4. **Agent Identification**: Always pass `agent_id` with requests to ensure correct routing.