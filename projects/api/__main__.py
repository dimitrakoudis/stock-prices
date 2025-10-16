import os
from pathlib import Path

import uvicorn
from dotenv import load_dotenv
from stock_prices.api.core import get_app

if __name__ == "__main__":
    load_dotenv(Path(__file__).parent / ".env")
    uvicorn.run(
        get_app(),
        host=os.getenv("API_SERVER_HOST", "0.0.0.0"),
        port=int(os.getenv("API_SERVER_PORT", "8000")),
    )
