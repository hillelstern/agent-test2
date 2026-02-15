import { useState } from 'react'

import { askQuestion, uploadPaper } from './api/client'
import { ChatPanel } from './components/ChatPanel'
import { ConceptMap } from './components/ConceptMap'

export default function App() {
  const [paper, setPaper] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleUpload = async (event) => {
    const file = event.target.files?.[0]
    if (!file) return

    setLoading(true)
    setError('')
    try {
      const response = await uploadPaper(file)
      setPaper(response)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main style={{ maxWidth: 900, margin: '0 auto', fontFamily: 'Arial, sans-serif', padding: 24 }}>
      <h1>ResearchPilot</h1>
      <p>Upload a scientific paper PDF and get summary, equations, concept map, and grounded Q&A.</p>
      <input type="file" accept="application/pdf" onChange={handleUpload} disabled={loading} />
      {loading ? <p>Analyzing document…</p> : null}
      {error ? <p style={{ color: 'red' }}>{error}</p> : null}

      {paper ? (
        <>
          <section>
            <h2>{paper.title}</h2>
            <h3>Summary</h3>
            <p>{paper.summary}</p>
          </section>
          <section>
            <h3>Key Equations</h3>
            <ul>
              {paper.equations.map((eq, idx) => (
                <li key={idx}><code>{eq.equation}</code> — {eq.explanation}</li>
              ))}
            </ul>
          </section>
          <ConceptMap conceptMap={paper.concept_map} />
          <ChatPanel onAsk={(q) => askQuestion(paper.paper_id, q)} disabled={!paper} />
        </>
      ) : null}
    </main>
  )
}
