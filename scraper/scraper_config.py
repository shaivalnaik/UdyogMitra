from pathlib import Path

BASE_URL = "https://industry.maharashtra.gov.in"
START_URLS = [f"{BASE_URL}/en/site-map", f"{BASE_URL}/en"]
ALLOWED_PREFIXES = ("/en",)          # add "/mr" for Marathi pages
SKIP_PATHS = ("/en/quicktabs", "/en/search")
SKIP_EXTENSIONS = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".css", ".js",
                   ".zip", ".mp4", ".mp3", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx")

USER_AGENT = "UdyogMitra-StudentProject/1.0"
DELAY_SECONDS = 1.0
TIMEOUT = 30
MAX_URLS = 2000
MIN_WORDS = 30

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
OUTPUT_FILE = RAW_DIR / "pages.jsonl"
FAILED_FILE = RAW_DIR / "failed.txt"
