"""A compact Life Kernel: events, workspace, intent board and reflections."""
from __future__ import annotations

import argparse
import json
import time

INTENT_STATES = {"proposed", "active", "waiting", "done", "dropped", "expired"}


class IntentBoard:
    def __init__(self):
        self.items: dict[str, dict] = {}
        self._seq = 0

    @staticmethod
    def _norm(text: str) -> str:
        return "".join(text.lower().split())

    def propose(self, text: str, person: str = "owner", priority: float = 1.0) -> dict:
        key = self._norm(text)
        for item in self.items.values():
            if item["person"] == person and item["status"] in {"proposed", "active", "waiting"} and self._norm(item["text"]) == key:
                item["priority"] = max(item["priority"], priority)
                return item
        self._seq += 1
        item = {"id": self._seq, "text": text.strip(), "person": person, "priority": priority,
                "status": "proposed", "created": int(time.time())}
        self.items[str(self._seq)] = item
        return item

    def transition(self, intent_id: str, status: str) -> dict:
        if status not in INTENT_STATES:
            raise ValueError("invalid status")
        item = self.items[str(intent_id)]
        item["status"] = status
        return item

    def open_items(self, person: str | None = None) -> list[dict]:
        rows = [i for i in self.items.values() if i["status"] in {"proposed", "active", "waiting"}]
        if person is not None:
            rows = [i for i in rows if i["person"] == person]
        return sorted(rows, key=lambda x: -x["priority"])


class LifeKernel:
    def __init__(self, identity: str = "大肥鱼"):
        self.identity = identity
        self.events: list[dict] = []
        self.intents = IntentBoard()
        self.reflections: list[dict] = []

    def record(self, kind: str, text: str, person: str = "owner") -> dict:
        ev = {"kind": kind, "text": text, "person": person, "at": int(time.time())}
        self.events.append(ev)
        return ev

    def reflect(self) -> dict:
        insight = {"at": int(time.time()), "events_seen": len(self.events),
                   "open_intents": len(self.intents.open_items()),
                   "summary": "把最近的事件沉淀成可执行的挂念与教训"}
        self.reflections.append(insight)
        return insight

    def workspace(self) -> dict:
        return {"identity": self.identity, "recent_events": [e["text"] for e in self.events[-5:]],
                "open_intents": [i["text"] for i in self.intents.open_items()]}

    def to_json(self) -> str:
        return json.dumps({"identity": self.identity, "events": self.events, "intents": list(self.intents.items.values()),
                           "reflections": self.reflections}, ensure_ascii=False)

    @classmethod
    def from_json(cls, text: str) -> "LifeKernel":
        d = json.loads(text)
        k = cls(d.get("identity", "大肥鱼"))
        k.events = d.get("events", [])
        k.reflections = d.get("reflections", [])
        for item in d.get("intents", []):
            k.intents.items[str(item["id"])] = item
            k.intents._seq = max(k.intents._seq, int(item["id"]))
        return k


def demo() -> None:
    k = LifeKernel()
    k.record("chat", "主人说周五要面试")
    i1 = k.intents.propose("周五面试前提醒主人别紧张", person="owner:10001", priority=2.0)
    k.intents.propose("周五面试前提醒主人别紧张", person="owner:10001")  # dedupe
    k.intents.propose("另一个主人的挂念", person="owner:10002")
    k.intents.transition(i1["id"], "active")
    print("workspace:", json.dumps(k.workspace(), ensure_ascii=False))
    print("reflection:", k.reflect())
    print("roundtrip ok:", LifeKernel.from_json(k.to_json()).workspace()["open_intents"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="dafeiyu life kernel")
    ap.add_argument("command", nargs="?", default="demo", choices=["demo", "workspace"])
    args = ap.parse_args(argv)
    if args.command == "workspace":
        print(json.dumps(LifeKernel().workspace(), ensure_ascii=False, indent=2))
    else:
        demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
