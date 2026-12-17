import unittest
from optimizer import optimize_tac

class OptimizerTests(unittest.TestCase):
    def test_constant_chain_and_dead_assignment(self):
        source = "a = 10\nb = 20\nt1 = a + b\nt2 = t1 * 2\nt3 = t2 + 0\nunused = 100\nreturn t3"
        result, _ = optimize_tac(source)
        self.assertIn("return 60", result)
        self.assertNotIn("unused", result)

    def test_copy_and_algebraic(self):
        source = "a = b\nx = a + 0\nreturn x"
        result, _ = optimize_tac(source, ["copy", "algebraic"])
        self.assertIn("return b", result)

    def test_label_and_branch_preserved(self):
        source = "if x < 5 goto L1\nx = 3\nL1:\nreturn x"
        result, _ = optimize_tac(source)
        self.assertIn("goto L1", result)
        self.assertIn("L1:", result)

if __name__ == "__main__":
    unittest.main()
