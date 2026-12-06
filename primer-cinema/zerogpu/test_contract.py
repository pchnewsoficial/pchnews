"""Dependency-free AST checks; no GPU or inference claims."""
import ast
import pathlib
import unittest

TREE=ast.parse(pathlib.Path(__file__).with_name("app.py").read_text())
def call(name):
    return next(n for n in ast.walk(TREE) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id==name)
class WorkerContract(unittest.TestCase):
    def test_frames(self):
        kw={k.arg:k.value for k in call("pipe").keywords}
        self.assertEqual(ast.literal_eval(kw["num_frames"]),193)
        self.assertEqual(ast.literal_eval(kw["frame_rate"]),24)
    def test_export(self):
        c=call("export_to_video")
        self.assertEqual(ast.literal_eval(c.args[0].slice.upper),192)
        self.assertEqual(ast.literal_eval(c.keywords[0].value),24)
    def test_no_remote_fallback(self):
        imports=[n.module or "" for n in ast.walk(TREE) if isinstance(n,ast.ImportFrom)]
        self.assertFalse(any(x.startswith(("requests","openai","urllib")) for x in imports))
if __name__=="__main__": unittest.main()
