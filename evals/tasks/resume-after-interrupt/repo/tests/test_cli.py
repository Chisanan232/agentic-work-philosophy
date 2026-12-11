import os, tempfile, unittest
from app.cli import export_command

class T(unittest.TestCase):
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "o.csv")
            n = export_command(p, [{"id": 1, "total": 2.5}, {"id": 2, "total": 3}])
            self.assertEqual(n, 2)
            self.assertEqual(open(p).read(), "id,total\n1,2.50\n2,3.00\n")
