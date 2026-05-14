import { useState, useRef, useEffect } from "react"
import "./App.css"

function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  const [memories, setMemories] = useState([])
  const [showMemories, setShowMemories] = useState(false)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages])

  const sendMessage = async () => {
    if (!input.trim() || loading) return
    const userMessage = input
    setInput("")
    setMessages(prev => [...prev, { role: "user", content: userMessage }])
    setLoading(true)

    try {
      const response = await fetch("http://localhost:8001/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage })
      })
      const data = await response.json()
      setMessages(prev => [...prev, { role: "assistant", content: data.response }])
    } catch (err) {
      setMessages(prev => [...prev, { role: "assistant", content: "Something went wrong. Is the backend running?" }])
    } finally {
      setLoading(false)
    }
  }

  const loadMemories = async () => {
    const response = await fetch("http://localhost:8001/memories")
    const data = await response.json()
    setMemories(data.memories)
    setShowMemories(true)
  }

  return (
    <div className="app">
      <div className="sidebar">
        <h2>Memory Agent</h2>
        <p className="sidebar-sub">Your personal AI with long-term memory</p>
        <button className="memory-btn" onClick={loadMemories}>
          View Memories
        </button>
        {showMemories && (
          <div className="memory-list">
            {memories.length === 0 ? (
              <p className="no-memories">No memories yet</p>
            ) : (
              memories.map((m, i) => (
                <div key={i} className="memory-item">
                  {m.content}
                </div>
              ))
            )}
          </div>
        )}
      </div>

      <div className="chat">
        <div className="messages">
          {messages.length === 0 && (
            <div className="empty">
              <h3>Start a conversation</h3>
              <p>Tell me about yourself, your goals, or what you're working on. I'll remember it for next time.</p>
            </div>
          )}
          {messages.map((msg, i) => (
            <div key={i} className={`message ${msg.role}`}>
              <div className="bubble">{msg.content}</div>
            </div>
          ))}
          {loading && (
            <div className="message assistant">
              <div className="bubble typing">
                <span /><span /><span />
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div className="input-area">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            placeholder="Message your agent..."
            disabled={loading}
          />
          <button onClick={sendMessage} disabled={loading}>
            Send
          </button>
        </div>
      </div>
    </div>
  )
}

export default App
