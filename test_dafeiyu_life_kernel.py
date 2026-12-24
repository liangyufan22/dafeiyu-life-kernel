import unittest
import dafeiyu_life_kernel as mod


class LifeKernelTest(unittest.TestCase):
    def test_intent_dedupe_and_person_isolation(self):
        b = mod.IntentBoard()
        a = b.propose("提醒面试", person="p1")
        b.propose("提醒面试", person="p1")
        c = b.propose("提醒面试", person="p2")
        self.assertEqual(len(b.items), 2)
        self.assertEqual(b.open_items("p1")[0]["id"], a["id"])
        self.assertEqual(len(b.open_items("p2")), 1)

    def test_transition_and_validation(self):
        b = mod.IntentBoard()
        item = b.propose("x")
        self.assertEqual(b.transition(item["id"], "done")["status"], "done")
        with self.assertRaises(ValueError):
            b.transition(item["id"], "nope")

    def test_workspace_and_roundtrip(self):
        k = mod.LifeKernel()
        k.record("chat", "hello")
        k.intents.propose("明天提醒")
        k2 = mod.LifeKernel.from_json(k.to_json())
        self.assertEqual(k2.workspace(), k.workspace())


if __name__ == "__main__":
    unittest.main()
