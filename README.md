# AtliQ Internal RAG Assistant

A local starter for an internal document assistant with metadata based access filtering, basic PII redaction, an out-of-scope heuristic, source citations, and token cost telemetry.

## Run locally

1. Use Python 3.11 or 3.12 and create/activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and add a Groq API key from [Groq Console](https://console.groq.com/).
4. Put approved files under `data/public/`, `data/finance/`, `data/hr/`, or `data/executive/`. Supported formats: PDF, DOCX, TXT, Markdown, CSV.
5. Start with `streamlit run app.py`, then click **Index / refresh documents**.

The first index can download the sentence-transformer embedding model. Keep private source data out of Git; `data/` and local databases are ignored.

## Access rules

| Access profile | Documents available |
| --- | --- |
| employee | public |
| finance | public, finance |
| hr | public, hr |
| executive | public, finance, hr, executive |

Folders are labels assigned by the person preparing the data. Check source permissions before ingestion. Chroma applies the role filter in the retrieval query, before content is sent to the model.

## Security limits before real company use

The role picker is only for a local demo. It is not authentication. A deployed app must validate Microsoft Entra ID identity and derive role claims server-side; never let a user choose their own role. The local Chroma directory is also not a managed, multi-user security boundary. For Azure, use managed identity, private networking, Key Vault, encrypted Azure AI Search or a secured vector service, and per-user authorization checks. Review the selected model provider's data handling terms before sending company content.

PII patterns catch common email, phone, and US SSN formats only. Redaction is defense in depth, not a full privacy scanner. The off-topic detector is a small heuristic and will have both false positives and false negatives. The answer model is prompted to treat retrieved text as untrusted and cite sources, but model output still needs evaluation and monitoring.

## Monitoring and costs

The local SQLite log stores role, status, token counts, estimated cost, and timestamp. It does not store prompt or answer text. The example cost rate is an estimate: update `rag.py` for the current model price. A budget warning appears in the sidebar; this demo does not send alerts. Use Azure Monitor / Application Insights metrics and alert rules for shared deployments, and keep cost alert thresholds in deployment configuration.

## Azure deployment path

Containerize this app and deploy to Azure Container Apps or App Service. Add Entra ID authentication, Key Vault references, managed identity, HTTPS, private endpoints, and persistent/managed vector storage. Route logs and metrics to Application Insights. Configure CI to build the container and run a versioned evaluation dataset against a staging deployment before promoting it. This repository does not include Azure credentials, a production identity setup, or evaluation data, so deployment is not configured by default.

Suggested evaluation cases should include allowed and denied roles, source attribution, no-answer behavior, prompt injection documents, PII questions, and out-of-scope questions. Record retrieval relevance, groundedness, answer correctness, latency, and token cost. Use a stable, non-sensitive test corpus.
