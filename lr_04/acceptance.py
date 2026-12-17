"""Виконувана приймальна модель для варіанта 9: Сховище інструментів."""
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Optional
import time


@dataclass(frozen=True)
class ToolRequest:
    code: str
    signed: bool
    start: int
    end: int
    kits: int = 1


@dataclass
class ToolStorage:
    capacity: int = 5
    day_minutes: int = 480
    issued: dict[str, ToolRequest] = field(default_factory=dict)
    timed_out: set[str] = field(default_factory=set)
    audit_log: list[str] = field(default_factory=list)

    def max_occupied(self, extra: Optional[ToolRequest] = None) -> int:
        changes: dict[int, int] = defaultdict(int)
        active = list(self.issued.values())
        if extra is not None:
            active.append(extra)
        for req in active:
            changes[req.start] += req.kits
            changes[req.end] -= req.kits
        occupied = 0
        peak = 0
        for minute in sorted(changes):
            occupied += changes[minute]
            if occupied > peak:
                peak = occupied
        return peak

    def decide(self, req: ToolRequest) -> str:
        """Повертає рішення без зміни стану сховища."""
        if self.capacity <= 0:
            raise ValueError("Місткість сховища має бути додатною.")
        if not isinstance(req.code, str) or not req.code.strip():
            return "invalid-code"
        if not req.signed:
            return "denied-unsigned"
        if (
            isinstance(req.start, bool)
            or isinstance(req.end, bool)
            or not isinstance(req.start, int)
            or not isinstance(req.end, int)
            or not (0 <= req.start < req.end <= self.day_minutes)
        ):
            return "invalid-time"
        if isinstance(req.kits, bool) or not isinstance(req.kits, int) or not (1 <= req.kits <= self.capacity):
            return "invalid-kits"

        if req.code in self.issued:
            return "duplicate-retry" if self.issued[req.code] == req else "code-conflict"

        if self.max_occupied(extra=req) > self.capacity:
            return "storage-full"

        return "accepted"

    def submit(self, req: ToolRequest) -> str:
        decision = self.decide(req)
        if decision == "accepted":
            self.issued[req.code] = req
            self.timed_out.discard(req.code)
        self.audit_log.append(f"{req.code}:signed={req.signed}:[{req.start},{req.end}):{req.kits}->{decision}")
        return decision

    def expire_timeout(self, code: str) -> bool:
        """Переводить активний запит у стан тайм-ауту й звільняє зайняту ним місткість."""
        if code not in self.issued:
            return False
        del self.issued[code]
        self.timed_out.add(code)
        self.audit_log.append(f"TIMEOUT:{code}")
        return True


def scenarios():
    storage = ToolStorage(capacity=5)
    req_a = ToolRequest("A", True, 0, 120, 3)
    req_b = ToolRequest("B", True, 60, 180, 2)
    req_c = ToolRequest("C", True, 90, 150, 1)

    # R1: підпис, код, час
    yield "T01", "R1", storage.submit(ToolRequest("X1", False, 0, 60, 1)), "denied-unsigned"
    yield "T02", "R1", storage.submit(ToolRequest("X2", True, 60, 60, 1)), "invalid-time"
    yield "T03", "R1", storage.submit(ToolRequest("  ", True, 0, 60, 1)), "invalid-code"

    # R2: ліміт 5 наборів (1..5) та контроль перетинів
    yield "T04", "R2", storage.submit(ToolRequest("X3", True, 0, 60, 6)), "invalid-kits"
    yield "T05", "R2", storage.submit(req_a), "accepted"
    yield "T06", "R2", storage.submit(req_b), "accepted"
    yield "T07", "R2", storage.submit(req_c), "storage-full"

    # R3: ідентичний ретрай не змінює зайняту місткість
    yield "T08", "R3", storage.submit(req_a), "duplicate-retry"
    yield "T09", "R3", storage.max_occupied(), 5

    # R4: до тайм-ауту той самий код зі зміненим вмістом або зміненим часом -> code-conflict
    yield "T10", "R4", storage.submit(ToolRequest("A", True, 0, 120, 4)), "code-conflict"
    yield "T11", "R4", storage.submit(ToolRequest("A", True, 120, 240, 3)), "code-conflict"

    # R5 (обов'язковий експеримент): після тайм-ауту той самий код зі зміненим часом приймається
    assert storage.expire_timeout("A") is True
    yield "T12", "R5", storage.max_occupied(), 2
    yield "T13", "R5", storage.submit(ToolRequest("A", True, 120, 240, 3)), "accepted"
    yield "T14", "R5", storage.submit(ToolRequest("D", True, 150, 200, 1)), "storage-full"

    # R6: аудит-лог фіксує рішення та тайм-аут
    yield "T15", "R6", len(storage.audit_log) >= 12 and "TIMEOUT:A" in storage.audit_log, True


def trace(requirements: set[str], tests: list[tuple[str, str, object, object]]) -> dict[str, list[str]]:
    edges: dict[str, set[str]] = defaultdict(set)
    for test_id, targets, *_ in tests:
        for key in targets.split(","):
            if key not in requirements:
                raise ValueError(f"{test_id}: невідома вимога {key}")
            edges[key].add(test_id)
    return {r: sorted(edges[r]) for r in sorted(requirements)}


if __name__ == "__main__":
    t0 = time.perf_counter()
    cases = list(scenarios())
    elapsed_ms = (time.perf_counter() - t0) * 1000
    for test_id, req, got, expected in cases:
        print(f"{test_id} | {req} | {got} | {expected}")
        assert got == expected, f"{test_id}: очікувалось {expected!r}, отримано {got!r}"
    coverage = trace({"R1", "R2", "R3", "R4", "R5", "R6"}, cases)
    assert all(coverage.values()), "Не всі вимоги покрито тестами"
    assert elapsed_ms < 10.0, f"Перевищено час виконання: {elapsed_ms:.2f} мс"
    print("Trace:", coverage)
    print(f"усі приймальні перевірки пройдено ({elapsed_ms:.3f} мс)")
