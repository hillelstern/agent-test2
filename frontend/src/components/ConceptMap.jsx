export function ConceptMap({ conceptMap }) {
  if (!conceptMap) return null
  return (
    <section>
      <h3>Concept Map</h3>
      <p><strong>Nodes:</strong> {conceptMap.nodes.join(', ')}</p>
      <ul>
        {conceptMap.edges.map((edge, idx) => (
          <li key={idx}>{edge.source} ↔ {edge.target} (weight: {edge.weight})</li>
        ))}
      </ul>
    </section>
  )
}
