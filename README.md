<div align="center">

# Corrective RAG Agent

**A relevance-gated retrieval pipeline: an LLM judge decides whether retrieved context can answer the question before the agent uses it, with web search as the fallback, demonstrated on a video game catalog**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector%20store-555555)
![Tavily](https://img.shields.io/badge/Tavily-web%20search-555555)
![Pattern](https://img.shields.io/badge/pattern-corrective%20RAG-555555)

</div>

Standard retrieval-augmented generation trusts whatever the vector search returns, so when the answer isn't in the knowledge base, the model often answers confidently from irrelevant documents. This agent adds a step between retrieval and answering: an LLM judge reads the question and the retrieved documents and decides whether they're useful. If they are, the agent answers from them. If not, it searches the web instead. It follows the corrective-RAG pattern ([Yan et al., 2024](https://arxiv.org/abs/2401.15884)), with a simple yes/no LLM judge in place of the paper's trained evaluator. The example domain is a catalog of video games.

## At a glance
| | |
|---|---|
| **Problem** | Stop a RAG system from answering from documents that don't contain the answer. |
| **Approach** | A persistent ChromaDB vector store, three tools (semantic retrieval, an LLM relevance judge, and Tavily web search), and an agent whose prompt enforces retrieve, then judge, then search the web only if the retrieval wasn't useful. |
| **Result** | On three test questions, the two answerable from the catalog were answered from it, and the one that wasn't (a game not in the catalog) was correctly judged not useful and sent to web search. |
| **Stack** | Python, ChromaDB with OpenAI embeddings, OpenAI models, Tavily, Pydantic, Jupyter |

## How it works
```mermaid
flowchart LR
    Q["Question"] --> R["retrieve_game<br/>semantic search,<br/>distance scores"]
    R --> J{"evaluate_retrieval<br/>LLM judge:<br/>useful?"}
    J -->|"useful"| A["Answer from<br/>the catalog"]
    J -->|"not useful"| W["game_web_search<br/>Tavily"]
    W --> B["Answer from<br/>web results"]
```
- **`retrieve_game`:** semantic search over the vector store. Results come back as Pydantic-validated records with their distance scores.
- **`evaluate_retrieval`:** an LLM judge that returns `useful: true` or `false` with its reasoning. It's told to be conservative: if unsure, mark it not useful.
- **`game_web_search`:** Tavily web search, with results validated in Pydantic.
- **The agent** follows the retrieve, judge, search order set in its prompt, and a trace records every tool call and decision.

## Design decisions
- **A separate judge, not a distance threshold.** Similarity scores say how close a document is, not whether it answers the question. A judge that reads both can tell "a similar game" from "the right game."
- **Conservative by default.** When the judge is unsure, it sends the question to the web. A wasted web search costs far less than a confident wrong answer.
- **Reasoning with every verdict.** The judge explains each decision, so a wrong call can be traced.
- **Validated tool outputs.** Retrieval and web results are parsed into Pydantic models before the agent uses them.
- **Persistent vector store.** The catalog is embedded once and reused across sessions.

## Results
| Question | Tools called | Judge verdict | Answered from |
|---|---|---|---|
| When was Pokémon Gold and Silver released? | retrieve, evaluate | useful | catalog |
| Which one was the first 3D platformer Mario game? | retrieve, evaluate | useful | catalog |
| Was Mortal Kombat X released for PlayStation 5? | retrieve, evaluate, web search | not useful | web search |

Mortal Kombat X isn't in the catalog, so retrieval returned other games, the judge rejected them, and the agent went to the web.

## Limits
- Three test questions, so this demonstrates the behavior rather than measuring it.
- The judge's verdicts haven't been checked against human labels.

## What I'd do next
- Label a sample of retrievals as useful or not and measure the judge's agreement and error rates.
- Compare the judge against a simple distance threshold on the same questions.
- Grow the test set with questions that are partly answerable from the catalog.

## Files
| Path | What it is |
|---|---|
| `agent/01_build_vector_store.ipynb` | Builds the vector store, with outputs |
| `agent/02_corrective_rag_agent.ipynb` | Tools, judge and agent, with the run's outputs |
| `agent/lib/` | Agent framework used by the notebooks |
| `agent/games/` | The game catalog |

Originally a Udacity course project (Agentic AI Nanodegree, March 2026); Udacity provided the agent framework (`agent/lib/`) and game data. I wrote this README in collaboration with Claude.

---
<sub>Built by <b>Shane Lester</b>. <a href="https://www.linkedin.com/in/shane-l">LinkedIn</a> · <a href="https://github.com/Shane-Lester100">GitHub</a></sub>
