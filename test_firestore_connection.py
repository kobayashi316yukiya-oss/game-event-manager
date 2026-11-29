import firebase_admin
from firebase_admin import credentials, firestore

PROJECT_ID = "game-event-manager-7a8bd"

cred = credentials.ApplicationDefault()

firebase_admin.initialize_app(
    cred,
    {"projectId": PROJECT_ID}
)

db = firestore.client()

print("Testing Firestore connection...")

docs = list(
    db.collection("events").limit(1).stream()
)

print("Firestore connection: SUCCESS")
print(f"Documents retrieved: {len(docs)}")
