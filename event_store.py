from datetime import date

from google.api_core.exceptions import AlreadyExists
from firebase_admin import firestore

from event_id import generate_event_id


def register_event(db, event, collection_name="events"):
    required_fields = [
        "gameId",
        "title",
        "startDate",
        "endDate"
    ]

    for field in required_fields:
        value = event.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid field: {field}")

    start = date.fromisoformat(event["startDate"])
    end = date.fromisoformat(event["endDate"])

    if start.isoformat() != event["startDate"]:
        raise ValueError("Invalid startDate format")

    if end.isoformat() != event["endDate"]:
        raise ValueError("Invalid endDate format")

    if start > end:
        raise ValueError("Invalid event period")

    event_id = generate_event_id(event)

    doc_ref = db.collection(
        collection_name
    ).document(event_id)

    data = dict(event)
    data["status"] = "pending"
    data["createdAt"] = firestore.SERVER_TIMESTAMP

    try:
        doc_ref.create(data)

        print(f"CREATED: {event['title']}")
        return "created"

    except AlreadyExists:
        print(f"SKIPPED: {event['title']}")
        return "skipped"
