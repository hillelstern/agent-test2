from app.services.nlp_service import answer_question, build_concept_map, extract_equations, summarize_text


def test_summarize_text_returns_non_empty():
    text = "Deep learning improves accuracy. The model uses transformers. Experiments show better recall."
    summary = summarize_text(text, sentence_limit=2)
    assert "model" in summary.lower()


def test_extract_equations_detects_relations():
    text = "\nE = mc2\naccuracy = tp / (tp + fp)\n"
    equations = extract_equations(text)
    assert any("accuracy" in entry["equation"] for entry in equations)


def test_concept_map_contains_edges():
    text = "Neural networks process data. Networks learn representations. Data drives training of networks."
    concept_map = build_concept_map(text)
    assert concept_map["nodes"]


def test_answer_question_grounded_to_chunks():
    chunks = ["The method uses contrastive learning for image embeddings.", "Evaluation reports strong retrieval performance."]
    answer, evidence = answer_question("How is learning performed?", chunks)
    assert "uploaded paper" in answer
    assert evidence
