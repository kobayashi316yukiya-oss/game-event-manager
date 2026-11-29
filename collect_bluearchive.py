import argparse
import json
from datetime import date

import firebase_admin
from firebase_admin import credentials, firestore

from test_bluearchive_extract import extract_events

from test_bluearchive_dedup import (
    fetch_news,
    remove_duplicates,
)

from test_bluearchive_firestore_format import (
    to_firestore_document,
)

from test_bluearchive_pipeline import (
    validate_document,
)

from event_id import generate_event_id

from existing_events import (
    load_existing_event_ids,
    is_existing_event,
)

from event_filter import (
    get_today_jst,
    is_expired_event,
)

from event_store import register_event


PROJECT_ID = "game-event-manager-7a8bd"
GAME_ID = "blue_archive"


def validate_candidate(document):
    valid, reason = validate_document(document)

    if not valid:
        return False, reason

    for field in [
        "gameId",
        "title",
        "startDate",
        "endDate"
    ]:
        value = document.get(field)

        if not isinstance(value, str):
            return False, f"Invalid field: {field}"

        if not value.strip():
            return False, f"Empty field: {field}"

    if document["gameId"] != GAME_ID:
        return False, "Invalid gameId"

    for field in ["startDate", "endDate"]:
        value = document[field]

        if date.fromisoformat(value).isoformat() != value:
            return False, f"Invalid format: {field}"

    return True, "OK"


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--write",
        action="store_true",
        help="Register new events in Firestore"
    )

    args = parser.parse_args()

    print("=== Blue Archive Collector ===")
    print("Mode:", "WRITE" if args.write else "DRY RUN")

    today = get_today_jst()
    print("Today (JST):", today.isoformat())

    # 1. Fetch official news
    rows = fetch_news()
    print("News count:", len(rows))

    # 2. Extract events
    all_events = []

    for item in rows:
        all_events.extend(extract_events(item))

    print("Extracted events:", len(all_events))

    # 3. Remove duplicates
    unique_events = remove_duplicates(all_events)

    print("Unique events:", len(unique_events))

    # 4. Connect to Firestore
    cred = credentials.ApplicationDefault()

    firebase_admin.initialize_app(
        cred,
        {"projectId": PROJECT_ID}
    )

    db = firestore.client()

    # 5. Load existing event IDs
    existing_ids = load_existing_event_ids(
        db,
        GAME_ID
    )

    # 6. Identify new events
    candidates = []
    duplicates = []
    invalid_documents = []
    expired_events = []

    for event in unique_events:
        document = to_firestore_document(event)

        valid, reason = validate_candidate(document)

        if not valid:
            invalid_documents.append({
                "title": document.get("title"),
                "reason": reason
            })
            continue

        if is_expired_event(document, today=today):
            expired_events.append({
                "title": document["title"],
                "endDate": document["endDate"]
            })
            continue

        event_id = generate_event_id(document)

        if is_existing_event(document, existing_ids):
            duplicates.append(document["title"])
            continue

        candidates.append(document)
        existing_ids.add(event_id)

    # 7. Preview registration candidates
    print("\n=== Registration Candidates ===")

    print(json.dumps(
        candidates,
        ensure_ascii=False,
        indent=2
    ))

    print("\n=== Duplicate Events ===")

    print(json.dumps(
        duplicates,
        ensure_ascii=False,
        indent=2
    ))

    print("\n=== Expired Events ===")

    print(json.dumps(
        expired_events,
        ensure_ascii=False,
        indent=2
    ))

    print("\n=== Invalid Documents ===")

    print(json.dumps(
        invalid_documents,
        ensure_ascii=False,
        indent=2
    ))

    # 8. Register events only in WRITE mode
    created = 0
    write_skipped = 0

    if args.write:
        if invalid_documents:
            raise RuntimeError(
                "Invalid documents detected. "
                "Registration cancelled."
            )

        if not rows or not all_events:
            raise RuntimeError(
                "No news or events extracted. "
                "Registration cancelled."
            )

        print("\n=== Firestore Registration ===")

        for document in candidates:
            result = register_event(db, document)

            if result == "created":
                created += 1
            elif result == "skipped":
                write_skipped += 1
            else:
                raise RuntimeError(
                    f"Unexpected result: {result}"
                )

    # 9. Summary
    print("\n=== Summary ===")
    print("News:", len(rows))
    print("Extracted:", len(all_events))
    print("Unique:", len(unique_events))
    print("New candidates:", len(candidates))
    print("Duplicates:", len(duplicates))
    print("Expired:", len(expired_events))
    print("Invalid:", len(invalid_documents))
    print("Created:", created)
    print("Write skipped:", write_skipped)
    print("Firestore writes:", created)

    if args.write:
        print("\nBlue Archive registration: PASS")
    else:
        print("\nBlue Archive dry run: PASS")


if __name__ == "__main__":
    main()
