from pydantic import BaseModel


class EquationExplanation(BaseModel):
    equation: str
    explanation: str


class ConceptEdge(BaseModel):
    source: str
    target: str
    weight: int


class ConceptMap(BaseModel):
    nodes: list[str]
    edges: list[ConceptEdge]


class PaperResponse(BaseModel):
    paper_id: int
    title: str
    summary: str
    equations: list[EquationExplanation]
    concept_map: ConceptMap


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    evidence: list[str]
