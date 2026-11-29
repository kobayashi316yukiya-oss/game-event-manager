import uuid

import firebase_admin
from firebase_admin import credentials, firestore

from event_id import generate_event_id
from event_store import register_event


PROJECT_ID = "game-event-manager-7a8bd"
COLLECTION_NAME = "_event_store_tests"

cred = credentials.ApplicationDefault()

firebase_admin.initialize_app(
    cred,
    {"projectId": PROJECT_ID}
)

db = firestore.client()

event = {
    "gameId": "blue_archive",
    "title": f"テストイベント-{uuid.uuid4().hex}",
    "startDate": "2026-12-01",
    "endDate": "2026-12-15",
    "status": "pending"
}

event_id = generate_event_id(event)

doc_ref = db.collection(
    COLLECTION_NAME
).document(event_id)


def register():
    return register_event(
        db,
        event,
        collection_name=COLLECTION_NAME
    )


def get_data():
    snapshot = doc_ref.get()

    if not snapshot.exists:
        raise RuntimeError("Test document not found")

    return snapshot.to_dict()


print("Testing event registration...")

try:
    # Test 1: New registration
    assert register() == "created"
    original = get_data()
    assert original["status"] == "pending"

    print("New registration: SUCCESS")

    # Test 2: Duplicate prevention
    assert register() == "skipped"
    assert get_data() == original

    print("Duplicate prevention: SUCCESS")

    # Test 3: Approved status preservation
    doc_ref.update({"status": "approved"})
    approved = get_data()

    assert register() == "skipped"
    assert get_data() == approved

    print("Approved status preservation: SUCCESS")

    # Test 4: Rejected status preservation
    doc_ref.update({"status": "rejected"})
    rejected = get_data()

    assert register() == "skipped"
    assert get_data() == rejected

    print("Rejected status preservation: SUCCESS")

finally:
    doc_ref.delete()

    if doc_ref.get().exists:
        raise RuntimeError("Test cleanup failed")

    print("Test document cleanup: SUCCESS")

print("Event store test: PASS")
