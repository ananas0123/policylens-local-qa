# PolicyLens — Local document Q&A with verifiable citations

An AI-assisted portfolio prototype for internal support or business knowledge bases. It demonstrates the retrieval and evidence-grounding part of a retrieval-augmented generation (RAG) workflow without exposing actual workplace records. All nine source excerpts are fictional.

## Run
Requires Python 3.10+; no third-party Python packages.

```sh
python app.py
```

Open http://127.0.0.1:8767. Enter a question or choose a sample. The default mode is deterministic offline lexical retrieval (BM25-style ranking with overlap gates), not an LLM. Exact excerpts are returned with their source IDs. If no passage ranks sufficiently, the tool abstains.

### Optional local model
Install and run Ollama locally and choose an installed model that supports its JSON-schema structured output. For example:

```sh
ollama pull qwen3:4b
# In a separate terminal after the local Ollama server is running:
POLICYLENS_MODEL=qwen3:4b python app.py
```

For PowerShell: `$env:POLICYLENS_MODEL="qwen3:4b"` before launching. Pick **Local LLM (Ollama)** in the UI. The model only selects source IDs from retrieved candidates. The backend rejects unknown, duplicated, malformed or unrequested output, then uses exact original source text rather than generated claims. If the model is unavailable or invalid, deterministic evidence is shown instead. The model API contract is mock-tested; live model quality and speed are not verified.

## Architecture

Question → input validation → lexical retrieval from local JSON → optional local evidence-ID selection → server-side validation → literal source quotations → linked sources in the UI.

- No external API keys, no internet needed for retrieval, no cloud transfers, no persistent query logs.
- Fixed fictional document corpus; there is no PDF ingestion or vector database.
- This is a demo for a trusted local machine, not a multi-user production service.
- Lexical ranking may miss synonyms or retrieve unrelated passages. The LLM selector can still select irrelevant passages; exact citations establish origin, not applicability. The assistant does not execute policies or make decisions.
- For real work, add authorized document ingestion, access controls, red-team and relevance evaluation, and human review.

## Verification
```sh
python -m unittest -v
```

Tests check refund, shipping address and account retrieval; out-of-scope abstention; literal source integrity; invalid model IDs and malformed structured output; local model contract using a mock; fallback mode; input validation; and HTTP endpoint behavior.

## Portfolio case
The prototype illustrates how a support team could retrieve relevant procedure passages while preserving provenance and avoiding free-form unsupported responses. It is an original AI-assisted demo, not client work. Run, review and adapt it before describing it as your own project.
