# Text-to-SQL Agent

A LangChain-based agent that converts natural-language questions into SQLite
queries against a sample bank database, with syntactic repair and semantic
review loops.

## How to run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# edit .env and set your LLM API key

# 3. Build the sample database (creates bank_database.db)
python create_table.py

# 4. Run the agent
python main.py
```

Type a question at the `Request:` prompt. Type `quit` or `exit` to stop.

## Architecture

```
User request
    │
    ▼
[generate]  ── query_chain ──► SQL
    │
    ▼
[syntactic_check]  ── execute_sql_safely
    │
    ├── error & attempts < MAX ──► [repair] ── repair_chain ──► SQL ──┐
    │                                                                │
    │                                                                ▼
    │                                                    (back to syntactic_check)
    │
    └── success ──► [semantic_review]  ── semantic_chain ──► need_change?
                          │
                          ├── True  ──► execute new_query  ──► final result
                          └── False ──► final result
```

Two distinct control paths, as required:

- **Syntactic reflection** is a real loop — capped at `MAX_SYNTACTIC_RETRIES` (default 3).
- **Semantic reflection** is a single forward pass — no loop, no second review.

## Checklist mapping

| Requirement | Implementation |
|---|---|
| LangChain is mandatory (prompts, LLM calls, chains) | `agent/chains.py`, `agent/prompts.py`, `agent/config.py` |
| Sample database setup script | `create_table.py` → `bank_database.db` |
| Engineered prompt with full DDL | `agent/schema.py` + `agent/prompts.py` |
| Syntactic validation module | `agent/db.py` → `execute_sql_safely` |
| Semantic review in a single model call | `agent/prompts.py` (`semantic_prompt`) + `agent/chains.py` (`semantic_chain`) |
| Max-iterations loop with two policies | `agent/text_to_sql.py` — `for/else` loop (syntactic), single pass (semantic) |

## Project structure

```
.
├── main.py                  # CLI entrypoint
├── create_table.py          # builds bank_database.db
├── bank_database.db         # generated, gitignored
├── scratch.ipynb            # test questions and outputs
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── agent/
    ├── __init__.py          # exposes `text_to_sql`
    ├── config.py            # env, db, model singletons
    ├── schema.py            # DDL string for prompts
    ├── prompts.py           # 3 prompt templates
    ├── chains.py            # SemanticCheck model + query_chain, repair_chain, semantic_chain
    ├── db.py                # execute_sql_safely
    └── text_to_sql.py       # orchestrator
```

## Sample runs

| # | Question | Path |
|---|---|---|
| 1 | List all customers whose phone number starts with '0912'. | generate → execute → semantic (no change) |
| 2 | Report the total balance of all inactive (Inactive) accounts. | generate → execute → semantic (no change) |

Raw outputs are in `scratch.ipynb`.

## Design notes

- **`"Transaction"` is quoted in the schema.** `Transaction` is a SQLite
  reserved keyword. The schema string tells the model to use `"Transaction"`
  so generation produces valid SQL on the first try. Without this, almost every
  Transaction query would enter the repair loop — which would mask a schema
  contract bug as a model mistake.
- **`CANNOT_ANSWER` is a sentinel.** The generation prompt returns this exact
  string when the schema cannot answer the request. `text_to_sql` checks for
  it and short-circuits before execution. This separates "schema can't answer"
  from "model wrote broken SQL" — two different failure modes.
- **Semantic review is one pass.** The assignment requires a single forward
  call for semantic analysis. The graph has no back-edge from `semantic_review`
  to itself, and the prompt explicitly says "there will be no further round."
- **Syntactic loop uses `for/else`.** The `else` branch fires only if every
  repair attempt failed — clean exhaustion detection without a flag variable.
- **Semantic fix failure falls back to the original result.** If the semantic
  reviewer produces a corrected query that itself fails to execute, the
  original (working) result is returned rather than an error.

## Environment variables

| Variable | Purpose |
|---|---|
| `LLM_API_KEY` | API key (name depends on your provider) |