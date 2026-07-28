import { FormEvent, useEffect, useState } from 'react'
import './App.css'

type User = {
  id: number
  name: string
  location: string
  email: string
  created_at: string
}

type Conversation = {
  id: string
  created_at: string
}

type Message = {
  id: number
  role: 'user' | 'assistant'
  content: string
  created_at: string
}

type ConversationDetail = {
  id: string
  created_at: string
  messages: Message[]
}

const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000'

function App() {
  const [authMode, setAuthMode] = useState<'login' | 'signup'>('login')
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('token'))
  const [user, setUser] = useState<User | null>(null)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const [location, setLocation] = useState('')
  const [error, setError] = useState('')
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [selectedConversation, setSelectedConversation] = useState<Conversation | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [newMessage, setNewMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [sending, setSending] = useState(false)
  const [chatError, setChatError] = useState('')

  useEffect(() => {
    if (!token) return
    loadProfile()
    loadConversations()
  }, [token])

  const authHeaders = token ? { Authorization: `Bearer ${token}` } : {}

  async function apiRequest(path: string, options: RequestInit = {}) {
    const response = await fetch(`${API_BASE}${path}`, {
      headers: {
        'Content-Type': 'application/json',
        ...authHeaders,
        ...options.headers,
      },
      ...options,
    })

    const text = await response.text()
    const data = text ? JSON.parse(text) : null
    if (!response.ok) {
      throw new Error(data?.detail || data?.message || response.statusText)
    }
    return data
  }

  async function login(emailValue: string, passwordValue: string) {
    const form = new URLSearchParams()
    form.set('username', emailValue)
    form.set('password', passwordValue)

    const response = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: form.toString(),
    })

    const data = await response.json()
    if (!response.ok) {
      throw new Error(data?.detail || data?.message || response.statusText)
    }
    return data
  }

  async function loadProfile() {
    try {
      const data = await apiRequest('/auth/me')
      setUser(data)
    } catch (err) {
      setUser(null)
      setToken(null)
      localStorage.removeItem('token')
    }
  }

  async function loadConversations() {
    setLoading(true)
    try {
      const data = await apiRequest('/chat/conversations')
      setConversations(data)
      if (data.length > 0) {
        selectConversation(data[0])
      }
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
    }
  }

  async function selectConversation(conversation: Conversation) {
    setSelectedConversation(conversation)
    setLoading(true)
    try {
      const data: ConversationDetail = await apiRequest(`/chat/conversations/${conversation.id}`)
      setMessages(data.messages)
    } catch (err) {
      setError((err as Error).message)
      setMessages([])
    } finally {
      setLoading(false)
    }
  }

  async function handleLogin(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setLoading(true)
    try {
      const data = await login(email, password)
      setToken(data.access_token)
      localStorage.setItem('token', data.access_token)
      setAuthMode('login')
      setEmail('')
      setPassword('')
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
    }
  }

  async function handleSignup(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setLoading(true)
    try {
      await apiRequest('/auth/signup', {
        method: 'POST',
        body: JSON.stringify({
          name,
          location,
          email,
          password,
        }),
      })
      setAuthMode('login')
      setName('')
      setLocation('')
      setPassword('')
      setError('Account created. You may now log in.')
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
    }
  }

  async function createConversation() {
    if (!token) return
    setLoading(true)
    try {
      const conversation: Conversation = await apiRequest('/chat/conversations', {
        method: 'POST',
      })
      setConversations((prev) => [conversation, ...prev])
      await selectConversation(conversation)
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
    }
  }

  async function sendMessage(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!newMessage.trim()) return
    setSending(true)
    setChatError('')
    try {
      let conversation = selectedConversation
      if (!conversation) {
        const newConv = await apiRequest('/chat/conversations', { method: 'POST' })
        conversation = newConv
        setConversations((prev) => [conversation, ...prev])
        setSelectedConversation(conversation)
      }

      const userMessage: Message = {
        id: Date.now(),
        role: 'user',
        content: newMessage,
        created_at: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, userMessage])

      const data = await apiRequest('/chat', {
        method: 'POST',
        body: JSON.stringify({ chat_id: conversation.id, message: newMessage }),
      })

      setMessages((prev) => [
        ...prev,
        { ...userMessage },
        {
          id: Date.now() + 1,
          role: 'assistant',
          content: data.reply,
          created_at: new Date().toISOString(),
        },
      ])
      setNewMessage('')
    } catch (err) {
      setChatError((err as Error).message)
    } finally {
      setSending(false)
    }
  }

  function handleLogout() {
    setToken(null)
    setUser(null)
    localStorage.removeItem('token')
    setConversations([])
    setSelectedConversation(null)
    setMessages([])
  }

  function formatDate(value: string) {
    return new Date(value).toLocaleString(undefined, {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  if (!token) {
    return (
      <div className="auth-shell">
        <div className="auth-card">
          <header className="auth-header">
            <h1>Mental Health Chatbot</h1>
            <p>Sign in or register to start a private chat session.</p>
          </header>

          <div className="auth-tabs">
            <button
              type="button"
              className={authMode === 'login' ? 'active' : ''}
              onClick={() => {
                setAuthMode('login')
                setError('')
              }}
            >
              Login
            </button>
            <button
              type="button"
              className={authMode === 'signup' ? 'active' : ''}
              onClick={() => {
                setAuthMode('signup')
                setError('')
              }}
            >
              Sign Up
            </button>
          </div>

          {authMode === 'login' ? (
            <form className="auth-form" onSubmit={handleLogin}>
              <label>
                Email
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                />
              </label>
              <label>
                Password
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                />
              </label>
              <button type="submit" className="primary-button" disabled={loading}>
                {loading ? 'Signing in…' : 'Sign in'}
              </button>
            </form>
          ) : (
            <form className="auth-form" onSubmit={handleSignup}>
              <label>
                Name
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                />
              </label>
              <label>
                Location
                <input
                  type="text"
                  required
                  value={location}
                  onChange={(event) => setLocation(event.target.value)}
                />
              </label>
              <label>
                Email
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                />
              </label>
              <label>
                Password
                <input
                  type="password"
                  required
                  minLength={8}
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                />
              </label>
              <button type="submit" className="primary-button" disabled={loading}>
                {loading ? 'Creating account…' : 'Create account'}
              </button>
            </form>
          )}

          {error ? <div className="error-message">{error}</div> : null}
        </div>
      </div>
    )
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-header">
          <div>
            <h2>Welcome back</h2>
            <p>{user?.name || user?.email}</p>
          </div>
          <button type="button" className="secondary-button" onClick={handleLogout}>
            Logout
          </button>
        </div>

        <div className="sidebar-actions">
          <button type="button" className="primary-button" onClick={createConversation}>
            + New chat
          </button>
          <p className="sidebar-note">Choose a conversation to continue your chat.</p>
        </div>

        <div className="conversation-list">
          {loading && !selectedConversation ? (
            <div className="status">Loading conversations…</div>
          ) : conversations.length === 0 ? (
            <div className="status">No conversations yet. Start a new chat.</div>
          ) : (
            conversations.map((conversation) => (
              <button
                type="button"
                key={conversation.id}
                className={`conversation-item ${selectedConversation?.id === conversation.id ? 'active' : ''}`}
                onClick={() => selectConversation(conversation)}
              >
                <span>Conversation</span>
                <small>{formatDate(conversation.created_at)}</small>
              </button>
            ))
          )}
        </div>
      </aside>

      <main className="chat-panel">
        <div className="chat-header">
          <div>
            <h1>Mental Health Companion</h1>
            <p>Supportive chat for your wellbeing.</p>
          </div>
          {selectedConversation ? (
            <span className="conversation-meta">Started {formatDate(selectedConversation.created_at)}</span>
          ) : null}
        </div>

        <section className="chat-window">
          {loading ? (
            <div className="status">Loading chat…</div>
          ) : selectedConversation ? (
            <div className="messages">
              {messages.length === 0 ? (
                <div className="status">This conversation is empty. Send your first message.</div>
              ) : (
                messages.map((message) => (
                  <div key={message.id} className={`message-row ${message.role}`}>
                    <div className="message-role">{message.role === 'user' ? 'You' : 'Bot'}</div>
                    <div className="message-content">{message.content}</div>
                  </div>
                ))
              )}
            </div>
          ) : (
            <div className="status">Select a conversation or start a new chat.</div>
          )}
        </section>

        <form className="chat-input" onSubmit={sendMessage}>
          <textarea
            value={newMessage}
            onChange={(event) => setNewMessage(event.target.value)}
            placeholder="Type your message here..."
            rows={3}
          />
          <div className="chat-actions">
            <button type="submit" className="primary-button" disabled={sending || !newMessage.trim()}>
              {sending ? 'Sending…' : 'Send message'}
            </button>
          </div>
          {error ? <div className="error-message">{error}</div> : null}
          {chatError ? <div className="error-message">{chatError}</div> : null}
        </form>
      </main>
    </div>
  )
}

export default App
