import importlib.util
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path


TOOL = Path(__file__).parents[1] / "tools" / "non_nasa_capture.py"
SPEC = importlib.util.spec_from_file_location("non_nasa_capture", TOOL)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class CaptureToolTest(unittest.TestCase):
    def capture(self, text):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False)
        handle.write(text)
        handle.close()
        self.addCleanup(Path(handle.name).unlink)
        return Path(handle.name)

    def test_parses_raw_and_decoded_records(self):
        path = self.capture(
            "[00:00:00.000][D][samsung_ac:1]: RECV: {src:c8;dst:00;cmd:c2;raw:0102}\n"
            "[00:00:01.000][D][samsung_ac:1]: RECV: {src:00;dst:c8;cmd:20;"
            "command20:{target_temp:20°C; room_temp:17°C; power:1}}\n"
        )
        records = MODULE.parse_capture(path)
        self.assertEqual(records[0].raw, b"\x01\x02")
        self.assertEqual(dict(records[1].fields)["room_temp"], "17°C")

    def test_summary_distinguishes_raw_positions_and_decoded_fields(self):
        path = self.capture(
            "RECV: {src:c8;dst:00;cmd:c2;raw:0102}\n"
            "RECV: {src:c8;dst:00;cmd:c2;raw:0103}\n"
            "RECV: {src:00;dst:c8;cmd:20;command20:{room_temp:17°C; power:1}}\n"
        )
        rows = list(MODULE.summary_rows(path))
        self.assertIn("p0=constant(01)", rows[1][4])
        self.assertIn("p1=variable(02,03)", rows[1][4])
        self.assertIn("room_temp=constant(17°C)", rows[0][4])

    def test_compare_reports_field_and_raw_position_changes(self):
        left = self.capture(
            "RECV: {src:c8;dst:00;cmd:c2;raw:0102}\n"
            "RECV: {src:00;dst:c8;cmd:20;command20:{room_temp:17°C}}\n"
        )
        right = self.capture(
            "RECV: {src:c8;dst:00;cmd:c2;raw:0104}\n"
            "RECV: {src:00;dst:c8;cmd:20;command20:{room_temp:23°C}}\n"
        )
        rows = list(MODULE.compare_rows(left, right))
        self.assertIn("field.room_temp:17°C->23°C", rows[0][5])
        self.assertIn("raw.p1:02->04", rows[1][5])

    def test_csv_output_is_stable(self):
        output = io.StringIO()
        with redirect_stdout(output):
            MODULE.emit([["00", "c8", "20", "1", "decoded"]], ["src", "dst", "cmd", "count", "observations"], True)
        self.assertEqual(output.getvalue(), "src,dst,cmd,count,observations\n00,c8,20,1,decoded\n")


if __name__ == "__main__":
    unittest.main()
