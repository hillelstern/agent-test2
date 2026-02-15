const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000'

export async function uploadPaper(file) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_BASE}/papers`, { method: 'POST', body: formData })
  if (!response.ok) {
    throw new Error((await response.json()).detail ?? 'Upload failed')
  }
  return response.json()
}

export async function askQuestion(paperId, question) {
  const response = await fetch(`${API_BASE}/papers/${paperId}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })

  if (!response.ok) {
    throw new Error((await response.json()).detail ?? 'Question failed')
  }

  return response.json()
}
