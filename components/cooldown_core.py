"""User configured GTA 5RP cooldown reminders. No game input is sent."""

import json
import os
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Cooldown:
    name: str
    duration_seconds: int
    ends_at: float | None = None

    def __post_init__(self):
        self.name = self.name.strip()
        if not 1 <= len(self.name) <= 50:
            raise ValueError("Название должно содержать от 1 до 50 символов")
        if not 1 <= self.duration_seconds <= 86400:
            raise ValueError("Длительность должна быть от 1 секунды до 24 часов")

    def start(self, now: float | None = None) -> None:
        self.ends_at = (time.time() if now is None else now) + self.duration_seconds

    def stop(self) -> None:
        self.ends_at = None

    def remaining(self, now: float | None = None) -> int:
        if self.ends_at is None:
            return 0
        current = time.time() if now is None else now
        return max(0, int(self.ends_at - current + 0.999))

    def to_dict(self) -> dict:
        return {"name": self.name, "duration_seconds": self.duration_seconds,
                "ends_at": self.ends_at}


class CooldownStore:
    def __init__(self, path: Path | None = None):
        base = Path(os.environ.get("APPDATA") or Path.home()) / "ScriptHub"
        self.path = path if path is not None else base / "cooldowns.json"

    def load(self) -> list[Cooldown]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return []
        if not isinstance(data, list):
            raise ValueError("Неверный формат файла таймеров")
        result = []
        for item in data:
            if not isinstance(item, dict):
                raise ValueError("Неверная запись таймера")
            name = item.get("name")
            seconds = item.get("duration_seconds")
            deadline = item.get("ends_at")
            if not isinstance(name, str) or type(seconds) is not int:
                raise ValueError("Неверные данные таймера")
            if deadline is not None and (type(deadline) not in (int, float) or deadline < 0):
                raise ValueError("Неверное время окончания")
            result.append(Cooldown(name, seconds, deadline))
        return result

    def save(self, items: list[Cooldown]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps([item.to_dict() for item in items],
                                        ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temporary, self.path)
