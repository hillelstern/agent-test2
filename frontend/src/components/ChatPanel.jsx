import { useState } from 'react'

export function ChatPanel({ onAsk, disabled }) {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (!question.trim()) return

    const q = question.trim()
    setQuestion('')
    try {
      const response = await onAsk(q)
      setMessages((prev) => [...prev, { role: 'user', text: q }, { role: 'assistant', text: response.answer, evidence: response.evidence }])
    } catch (error) {
      setMessages((prev) => [...prev, { role: 'assistant', text: error.message }])
    }
  }

  return (
    <section>
      <h3>Grounded Q&A</h3>
      <form onSubmit={handleSubmit}>
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask about the uploaded paper"
          disabled={disabled}
        />
        <button type="submit" disabled={disabled}>Ask</button>
      </form>
      {messages.map((msg, idx) => (
        <article key={idx}>
          <strong>{msg.role}:</strong> {msg.text}
          {msg.evidence?.length ? <ul>{msg.evidence.map((ev, i) => <li key={i}>{ev}</li>)}</ul> : null}
        </article>
      ))}
    </section>
  )
}
