import os
import time
from datetime import datetime, timezone

from pymongo import MongoClient


def main() -> None:
    mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    mongo_db = os.getenv("MONGO_DB", "devops_lab")
    interval_seconds = int(os.getenv("WORKER_INTERVAL_SECONDS", "15"))

    client = MongoClient(mongo_url)
    database = client[mongo_db]
    collection = database["worker_heartbeats"]

    while True:
        collection.insert_one(
            {
                "service": "worker",
                "status": "alive",
                "created_at": datetime.now(timezone.utc),
            }
        )
        print("Worker heartbeat saved", flush=True)
        time.sleep(interval_seconds)


if __name__ == "__main__":
    main()
