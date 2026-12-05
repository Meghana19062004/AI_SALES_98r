import json
from pathlib import Path
from typing import Any, Dict, List


class BookingSystem:
    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.storage_path.exists():
            self.storage_path.write_text('[]', encoding='utf-8')

    def load_bookings(self) -> List[Dict[str, Any]]:
        try:
            return json.loads(self.storage_path.read_text(encoding='utf-8') or '[]')
        except json.JSONDecodeError:
            return []

    def save_bookings(self, bookings: List[Dict[str, Any]]) -> None:
        self.storage_path.write_text(json.dumps(bookings, indent=2), encoding='utf-8')

    def add_booking(self, booking_data: Dict[str, Any]) -> None:
        bookings = self.load_bookings()
        bookings.append(booking_data)
        self.save_bookings(bookings)

    def list_bookings(self) -> List[Dict[str, Any]]:
        return self.load_bookings()
