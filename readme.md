# Week 5 Assessment - RAG + Enterprise Data

## Which file is which task
| Task | Run command | Main code | Output file (outputs/) |
|---|---|---|---|
| 1 Ingestion | `python -m tasks.task1_ingestion` | services/loader.py, ingestion.py, queue.py | task1_ingestion_output.txt |
| 2 Hybrid search | `python -m tasks.task2_search` | services/search.py | task2_search_output.txt |
| 3 Security | `python -m tasks.task3_security` | services/sql_tools.py, router.py, rag.py | task3_security_output.txt |
| 4 Evaluation | `python -m tasks.task4_evaluation` | services/evaluation.py, views/reports.py | task4_evaluation_output.txt, task4_experiment_log.md, task4_client_summary.md |

## Folders (app/)
config = settings, models = request schema, routes = endpoints, controllers = request handling,
middelware = role check, services = business logic, utils = hashing/chunking/LLM, views = output and reports.

## Setup (Windows PowerShell)
Needs: Python 3.12, Docker Desktop (running), Ollama, Tesseract OCR.

    py -3.12 -m venv venv
    .\venv\Scripts\python -m pip install -r requirements.txt
    copy .env.example .env
    ollama pull llama3.2:3b
    ollama pull all-minilm
    docker compose up -d

## Run
    .\venv\Scripts\python -m tasks.task1_ingestion
    .\venv\Scripts\python -m tasks.task2_search
    .\venv\Scripts\python -m tasks.task3_security
    .\venv\Scripts\python -m tasks.task4_evaluation --limit 3
    .\venv\Scripts\python -m tasks.task4_evaluation

The first run of task 2 downloads the cross-encoder model (internet needed).

## API
    .\venv\Scripts\python -m uvicorn app.main:app --reload
Open http://127.0.0.1:8000/docs. Headers: x-role = employee | hr, x-emp-id = E001.

## Optional: Celery + Redis queue
Set QUEUE_BACKEND=celery in .env, then in a second terminal:

    .\venv\Scripts\python -m celery -A app.services.queue.celery_app worker --pool=solo -l info

## Decisions
- RRF (k=60): merges BM25 and vector ranks without mixing their different score scales.
- Role filter before ranking: a blocked chunk can never reach the reranker or the LLM.
- SQL templates + validated parameters + read-only user: three separate safety layers.
- Vector index is a numpy matrix in a JSON store: enough for this data size, no extra server.
- RAGAS is scored on the 12 answerable questions; the 3 unanswerable are checked as refusals.
- x-role header is for the demo only; production needs a verified login token.
