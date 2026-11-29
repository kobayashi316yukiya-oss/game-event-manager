import uuid

import firebase_admin
from firebase_admin import credentials, firestore

from existing_events import (
    load_existing_event_ids,
    is_existing_event
)


PROJECT_ID = "game-event-manager-7a8bd"

COLLECTION_NAME = (
    "_existing_events_tests_" + uuid.uuid4().hex
)

cred = credentials.ApplicationDefault()

firebase_admin.initialize_app(
    cred,
    {"projectId": PROJECT_ID}
)

db = firestore.client()

collection = db.collection(COLLECTION_NAME)

created_refs = []

base_event = {
    "gameId": "blue_archive",
    "title": "テストイベント",
    "startDate": "2026-12-01",
    "endDate": "2026-12-15"
}


def create_test_document(event):
    ref = collection.document()
    created_refs.append(ref)
    ref.create(event)
    return ref


print("Testing existing event detection...")

try:
    test_events = []

    for status in ["pending", "approved", "rejected"]:
        event = dict(base_event)
        event["title"] = f"テストイベント-{status}"
        event["status"] = status

        create_test_document(event)
        test_events.append(event)

    existing_ids = load_existing_event_ids(
        db,
        "blue_archive",
        collection_name=COLLECTION_NAME
    )

    assert len(existing_ids) == 3

    # Tests 1-3: Existing events
    for event in test_events:
        assert is_existing_event(
            event, existing_ids
        )

        print(
            f"{event['status']} detection: SUCCESS"
        )

    # Test 4: New event
    new_event = dict(base_event)
    new_event["title"] = "新規イベント"

    assert not is_existing_event(
        new_event, existing_ids
    )

    print("New event detection: SUCCESS")

    # Test 5: Different event period
    changed_event = dict(test_events[0])
    changed_event["endDate"] = "2026-12-20"

    assert not is_existing_event(
        changed_event, existing_ids
    )

    print("Different period detection: SUCCESS")

    # Test 6: Invalid existing event
    invalid_event = dict(base_event)
    invalid_event["startDate"] = "invalid-date"

    create_test_document(invalid_event)

    try:
        load_existing_event_ids(
            db,
            "blue_archive",
            collection_name=COLLECTION_NAME
        )

    except RuntimeError as error:
        assert str(error) == (
            "Invalid existing events require review"
        )

        print("Invalid event detection: SUCCESS")

    else:
        raise AssertionError(
            "Invalid event was not detected"
        )

finally:
    for ref in created_refs:
        ref.delete()

    for ref in created_refs:
        assert not ref.get().exists

    print("Test document cleanup: SUCCESS")

print("Existing events test: PASS")
