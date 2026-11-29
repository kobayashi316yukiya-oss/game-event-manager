from datetime import date, datetime
from zoneinfo import ZoneInfo


def get_today_jst():
    """日本時間の現在日付を取得する"""
    return datetime.now(
        ZoneInfo("Asia/Tokyo")
    ).date()


def is_expired_event(event, today=None):
    """終了済みイベントかどうかを判定する"""

    if today is None:
        today = get_today_jst()

    end_date = date.fromisoformat(
        event["endDate"]
    )

    return end_date < today


def main():
    print("=== Event Filter Test ===")

    today = date(2026, 11, 29)

    test_cases = [
        ("Expired event", "2026-11-28", True),
        ("Ends today", "2026-11-29", False),
        ("Ongoing event", "2026-12-09", False),
        ("Future event", "2026-12-23", False),
    ]

    for name, end_date, expected in test_cases:
        event = {
            "endDate": end_date
        }

        result = is_expired_event(
            event,
            today=today
        )

        assert result == expected, (
            f"{name}: FAILED"
        )

        print(f"{name}: SUCCESS")

    print("Event filter test: PASS")


if __name__ == "__main__":
    main()
