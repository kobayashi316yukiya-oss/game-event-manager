import hashlib
import json
import unicodedata


def normalize_text(text):
    text = unicodedata.normalize("NFKC", str(text))
    return " ".join(text.split()).casefold()


def generate_event_id(event):
    identity = [
        normalize_text(event["gameId"]),
        normalize_text(event["title"]),
        event["startDate"],
        event["endDate"]
    ]

    raw = json.dumps(
        identity,
        ensure_ascii=False,
        separators=(",", ":")
    )

    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()


if __name__ == "__main__":
    event_a = {
        "gameId": "blue_archive",
        "title": "テストイベント",
        "startDate": "2026-12-01",
        "endDate": "2026-12-15",
        "status": "pending"
    }

    event_b = dict(event_a)
    event_b["status"] = "approved"

    event_c = dict(event_a)
    event_c["status"] = "rejected"

    event_d = dict(event_a)
    event_d["startDate"] = "2026-12-02"

    id_a = generate_event_id(event_a)
    id_b = generate_event_id(event_b)
    id_c = generate_event_id(event_c)
    id_d = generate_event_id(event_d)

    assert id_a == id_b == id_c
    assert id_a != id_d

    print("Event ID:", id_a)
    print("Same event ID: SUCCESS")
    print("Status independence: SUCCESS")
    print("Different event ID: SUCCESS")
    print("Event ID test: PASS")
