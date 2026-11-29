from datetime import date

from event_id import generate_event_id


def load_existing_event_ids(
    db,
    game_id,
    collection_name="events"
):
    existing_ids = set()
    scanned = 0
    invalid = 0

    docs = db.collection(collection_name).where(
        "gameId", "==", game_id
    ).stream()

    for doc in docs:
        scanned += 1
        event = doc.to_dict()

        try:
            for field in [
                "gameId",
                "title",
                "startDate",
                "endDate"
            ]:
                value = event.get(field)

                if not isinstance(value, str):
                    raise ValueError("Invalid field")

                if not value.strip():
                    raise ValueError("Empty field")

            start = date.fromisoformat(
                event["startDate"]
            )

            end = date.fromisoformat(
                event["endDate"]
            )

            if start.isoformat() != event["startDate"]:
                raise ValueError("Invalid startDate")

            if end.isoformat() != event["endDate"]:
                raise ValueError("Invalid endDate")

            if start > end:
                raise ValueError("Invalid event period")

            event_id = generate_event_id(event)
            existing_ids.add(event_id)

        except (KeyError, TypeError, ValueError):
            invalid += 1
            print(f"WARNING: Invalid document {doc.id}")

    print(f"Existing documents scanned: {scanned}")
    print(f"Existing unique event IDs: {len(existing_ids)}")
    print(f"Invalid documents: {invalid}")

    if invalid:
        raise RuntimeError(
            "Invalid existing events require review"
        )

    return existing_ids


def is_existing_event(event, existing_ids):
    event_id = generate_event_id(event)
    return event_id in existing_ids
