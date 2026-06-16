# Support Triage Agent

Install:
`pip install -r code/requirements.txt`

Run dev sample:
`python code/main.py --dev`

Run final predictions:
`python code/main.py`

Output is written to `support_tickets/output.csv`.
Dev traces are written to `code/traces.jsonl`.

The agent is deterministic and uses the local `data/` corpus only.

