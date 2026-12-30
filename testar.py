import time
import unittest
from unittest.mock import patch
import tkinter as tk
import numpy as np
import painel
from motor import Chunks, Gemma


class Tests(unittest.TestCase):
    def test_chunks(self):
        c = Chunks()
        block = np.ones(800, dtype="float32")
        for _ in range(35):
            self.assertIsNone(c.feed(block))
        for _ in range(3):
            self.assertIsNone(c.feed(block*0))
        self.assertEqual(len(c.feed(block*0)), 39*800)
        for _ in range(99):
            self.assertIsNone(c.feed(block))
        self.assertEqual(len(c.feed(block)), 80000)
        self.assertEqual(len(painel.convert(np.ones(44100, dtype="float32"), 44100)), 16000)

    @patch("motor.HTTPConnection")
    def test_gemma_contract(self, http):
        response = http.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"message":{"content":"Welcome"}}'
        self.assertEqual(Gemma("en")("Bem-vindos"), "Welcome")
        http.assert_called_once_with("127.0.0.1", 11434, timeout=35)
        self.assertIn(b"translategemma:4b", http.return_value.request.call_args.args[2])

    def test_panel(self):
        root = tk.Tk()
        try:
            p = painel.Panel(root)
            p.project()
            for i, expected in enumerate(("neighbor", "amar")):
                p.language.current(i)
                p.start(True)
                until = time.monotonic() + 15
                while p.end.instate(["!disabled"]) and time.monotonic() < until:
                    root.update()
                    time.sleep(0.025)
                self.assertIn(expected, p.label.cget("text"), p.status.get())
                self.assertNotIn("▁", p.translation.get())
                p.blackout()
                self.assertEqual(p.label.cget("text"), "")
                p.blackout()
            p.clear()
            self.assertEqual(p.label.cget("text"), "")
            p.close_projector()
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()
