from pathlib import Path

RANDOM_SEED = 42

CONFIDENCE_THRESHOLD = 0.28
RETRIEVAL_MIN_SCORE = 0.08
TOP_K_RETRIEVAL = 20
TOP_K_FINAL = 5
CHUNK_SIZE = 240
CHUNK_OVERLAP = 40

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
SUPPORT_DIR = ROOT_DIR / "support_tickets"
SAMPLE_CSV = SUPPORT_DIR / "sample_support_tickets.csv"
TICKETS_CSV = SUPPORT_DIR / "support_tickets.csv"
OUTPUT_CSV = SUPPORT_DIR / "output.csv"
TRACE_FILE = Path(__file__).resolve().parent / "traces.jsonl"

PRODUCTS = ("hackerrank", "claude", "visa")
OUTPUT_COLUMNS = ["Response", "Product Area", "Status", "Justification", "Request Type"]

ESCALATION_RESPONSE = "Escalate to a human"
OUT_OF_SCOPE_RESPONSE = "I am sorry, this is out of scope from my capabilities"
