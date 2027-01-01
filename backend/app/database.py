from gridfs import GridFS
from pymongo import MongoClient

from app.config import settings

client = MongoClient(
    settings.MONGODB_URL,
    connectTimeoutMS=settings.MONGODB_CONNECT_TIMEOUT_MS,
    serverSelectionTimeoutMS=settings.MONGODB_SERVER_SELECTION_TIMEOUT_MS,
    maxPoolSize=settings.MONGODB_MAX_POOL_SIZE,
    minPoolSize=settings.MONGODB_MIN_POOL_SIZE,
)

db = client[settings.DATABASE_NAME]

fs = GridFS(db)


# Collections

users = db["users"]
keywords = db["keywords"]
reservations = db["reservations"]
announcements = db["announcements"]

manuscripts = db["manuscripts"]
reviews = db["reviews"]

editorial_assignments = db["editorial_assignments"]
editorial_decisions = db["editorial_decisions"]

volumes = db["volumes"]
board_decisions = db["board_decisions"]

payment_rates = db["payment_rates"]
payment_records = db["payment_records"]

notifications = db["notifications"]
audit_events = db["audit_events"]


def create_indexes():
    users.create_index("email", unique=True)

    keywords.create_index("normalized_word")

    keywords.create_index("status")

    manuscripts.create_index("keyword_id")

    manuscripts.create_index("author_id")

    reviews.create_index("manuscript_id")
    notifications.create_index("user_id")
    reservations.create_index(
        "keyword_id",
        unique=True,
        partialFilterExpression={"status": "active"},
        name="unique_active_keyword_reservation",
    )
