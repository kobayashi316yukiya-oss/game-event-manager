import firebase_admin
from firebase_admin import credentials, firestore

PROJECT_ID = "game-event-manager-7a8bd"

cred = credentials.ApplicationDefault()

firebase_admin.initialize_app(
    cred,
    {"projectId": PROJECT_ID}
)

db = firestore.client()

doc_ref = db.collection("_connection_tests").document()

test_data = {
    "message": "GitHub Actions write test",
    "createdAt": firestore.SERVER_TIMESTAMP
}

print("Testing Firestore write...")

try:
    doc_ref.create(test_data)
    print("Firestore write: SUCCESS")

    snapshot = doc_ref.get()

    if not snapshot.exists:
        raise RuntimeError("Test document not found")

    if snapshot.to_dict().get("message") != test_data["message"]:
        raise RuntimeError("Test data mismatch")

    print("Firestore read verification: SUCCESS")

finally:
    doc_ref.delete()
    print("Test document cleanup: SUCCESS")

print("Firestore write test: PASS")
