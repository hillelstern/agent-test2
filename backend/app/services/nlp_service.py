import math
import re
from collections import Counter, defaultdict

STOPWORDS = {
    "the", "and", "for", "that", "with", "from", "this", "were", "have", "been", "into", "their",
    "about", "which", "paper", "using", "show", "results", "between", "method", "such", "than",
    "also", "these", "our", "can", "are", "is", "to", "of", "in", "a", "on", "an", "by", "as",
}


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def tokenize(text: str) -> list[str]:
    return re.findall(r"[A-Za-z]{3,}", text.lower())


def chunk_text(text: str, chunk_size_words: int) -> list[str]:
    words = text.split()
    if not words:
        return []
    return [" ".join(words[i:i + chunk_size_words]) for i in range(0, len(words), chunk_size_words)]


def summarize_text(text: str, sentence_limit: int = 5) -> str:
    sentences = split_sentences(text)
    if len(sentences) <= sentence_limit:
        return " ".join(sentences)

    token_counts = Counter(t for t in tokenize(text) if t not in STOPWORDS)
    sentence_scores = []
    for sentence in sentences:
        tokens = [t for t in tokenize(sentence) if t not in STOPWORDS]
        if not tokens:
            continue
        score = sum(token_counts[t] for t in tokens) / (len(tokens) + 1)
        sentence_scores.append((score, sentence))

    top_sentences = [s for _, s in sorted(sentence_scores, key=lambda x: x[0], reverse=True)[:sentence_limit]]
    ordered = [s for s in sentences if s in set(top_sentences)]
    return " ".join(ordered)


def extract_equations(text: str, max_items: int = 8) -> list[dict[str, str]]:
    eq_lines = []
    for line in text.splitlines():
        compact = line.strip()
        if (
            "=" in compact
            and 7 <= len(compact) <= 180
            and re.search(r"[0-9A-Za-z]\s*=\s*[0-9A-Za-z]", compact)
        ):
            eq_lines.append(compact)

    unique = []
    seen = set()
    for eq in eq_lines:
        if eq not in seen:
            seen.add(eq)
            unique.append(eq)

    results = []
    for eq in unique[:max_items]:
        lhs, rhs = (eq.split("=", maxsplit=1) + [""])[:2]
        explanation = f"This equation defines {lhs.strip()} in terms of {rhs.strip()} and is used as a core relation in the paper."
        results.append({"equation": eq, "explanation": explanation})
    return results


def build_concept_map(text: str, top_concepts: int = 12) -> dict[str, list]:
    sentences = split_sentences(text)
    corpus_tokens = [t for t in tokenize(text) if t not in STOPWORDS]
    counts = Counter(corpus_tokens)
    concepts = [w for w, _ in counts.most_common(top_concepts)]

    edges = defaultdict(int)
    concept_set = set(concepts)
    for sentence in sentences:
        present = [t for t in set(tokenize(sentence)) if t in concept_set]
        for i, source in enumerate(present):
            for target in present[i + 1:]:
                edge = tuple(sorted((source, target)))
                edges[edge] += 1

    edge_list = [
        {"source": source, "target": target, "weight": weight}
        for (source, target), weight in sorted(edges.items(), key=lambda x: x[1], reverse=True)[:20]
    ]
    return {"nodes": concepts, "edges": edge_list}


def answer_question(question: str, chunks: list[str], max_evidence: int = 3) -> tuple[str, list[str]]:
    q_tokens = [t for t in tokenize(question) if t not in STOPWORDS]
    if not q_tokens or not chunks:
        return "I couldn't find sufficient evidence in the uploaded paper.", []

    idf = Counter()
    for token in set(q_tokens):
        idf[token] = math.log((1 + len(chunks)) / (1 + sum(token in chunk.lower() for chunk in chunks))) + 1

    scored = []
    for chunk in chunks:
        chunk_l = chunk.lower()
        score = sum(idf[t] for t in q_tokens if t in chunk_l)
        if score > 0:
            scored.append((score, chunk))

    if not scored:
        return "I couldn't find sufficient evidence in the uploaded paper.", []

    top = [c for _, c in sorted(scored, key=lambda x: x[0], reverse=True)[:max_evidence]]
    answer = "Based on the uploaded paper, the most relevant points are: " + " ".join(t[:280] for t in top)
    return answer, top
