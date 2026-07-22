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
            "[00:00:00.000][I][samsung_ac:1]: NONNASA_RAW ts_ms=123 dir=RX src=00 dst=c8 "
            "cmd=20 checksum=OK frame=3200c8204b504e000110004ee234\n"
            "[00:00:00.000][D][samsung_ac:1]: RECV: {src:c8;dst:00;cmd:c2;raw:0102}\n"
            "[00:00:01.000][D][samsung_ac:1]: RECV: {src:00;dst:c8;cmd:20;"
            "command20:{target_temp:20°C; room_temp:17°C; power:1}}\n"
        )
        records = MODULE.parse_capture(path)
        self.assertEqual(records[0].raw, bytes.fromhex("3200c8204b504e000110004ee234"))
        self.assertTrue(records[0].complete_frame)
        self.assertEqual(records[0].timestamp_ms, 123)
        self.assertEqual(records[1].raw, b"\x01\x02")
        self.assertEqual(dict(records[2].fields)["room_temp"], "17°C")

    def test_summary_distinguishes_raw_positions_and_decoded_fields(self):
        path = self.capture(
            "RECV: {src:c8;dst:00;cmd:c2;raw:0102}\n"
            "RECV: {src:c8;dst:00;cmd:c2;raw:0103}\n"
            "RECV: {src:00;dst:c8;cmd:20;command20:{room_temp:17°C; power:1}}\n"
        )
        rows = list(MODULE.summary_rows(path))
        self.assertIn("b0=constant(01)", rows[1][7])
        self.assertIn("b1=variable(02,03)", rows[1][7])
        self.assertIn("room_temp=constant(17°C)", rows[0][7])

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
        self.assertIn("field.room_temp:17°C->23°C", rows[0][8])
        self.assertIn("b1:02->04", rows[1][8])

    def test_complete_frames_preserve_cmd20_unknown_checksum_and_direction(self):
        path = self.capture(
            "NONNASA_RAW ts_ms=1 dir=RX src=00 dst=c8 cmd=20 checksum=OK "
            "frame=3200c8204b504e000110004ee234\n"
            "NONNASA_RAW ts_ms=2 dir=TX src=d0 dst=00 cmd=b0 checksum=OK "
            "frame=32d000b01f1a1604c42100009234\n"
            "NONNASA_RAW ts_ms=3 dir=RX src=c8 dst=00 cmd=ab checksum=BAD "
            "frame=32c800ab01020304050607080034\n"
        )
        records = MODULE.parse_capture(path)
        self.assertEqual([record.direction for record in records], ["RX", "TX", "RX"])
        self.assertEqual(records[0].raw[-2:], b"\xe2\x34")
        self.assertEqual(records[2].cmd, "ab")
        self.assertFalse(records[2].checksum_valid)
        self.assertEqual(len(records[2].raw), 14)

    def test_compare_complete_frame_byte_positions_and_variant_counts(self):
        left = self.capture(
            "NONNASA_RAW ts_ms=1 dir=RX src=00 dst=c8 cmd=20 checksum=OK "
            "frame=3200c8204b504e000110004ee234\n"
        )
        right = self.capture(
            "NONNASA_RAW ts_ms=2 dir=RX src=00 dst=c8 cmd=20 checksum=BAD "
            "frame=3200c8204b514e000110004ee334\n"
        )
        row = list(MODULE.compare_rows(left, right))[0]
        self.assertIn("b5:50->51", row[8])
        self.assertIn("b12:e2->e3", row[8])
        self.assertEqual(row[6:8], ["1", "1"])

    def test_validation_requires_complete_raw_preflight(self):
        path = self.capture(
            "NONNASA_RAW ts_ms=1 dir=RX src=00 dst=c8 cmd=20 checksum=OK frame=3200c8204b504e000110004ee234\n"
            "NONNASA_RAW ts_ms=2 dir=RX src=c8 dst=00 cmd=f1 checksum=OK frame=32c800f101000200030004003d34\n"
            "NONNASA_RAW ts_ms=3 dir=RX src=c8 dst=00 cmd=ab checksum=OK frame=32c800ab00000000000000006334\n"
            "NONNASA_RAW ts_ms=4 dir=TX src=d0 dst=00 cmd=b0 checksum=OK frame=32d000b01f1a1604c42100009234\n"
        )
        passed, rows = MODULE.validation(path)
        self.assertTrue(passed)
        self.assertTrue(all(row[1] == "PASS" for row in rows))

    def test_csv_output_is_stable(self):
        output = io.StringIO()
        with redirect_stdout(output):
            MODULE.emit([["RX", "00", "c8", "20", "1"]], ["direction", "src", "dst", "cmd", "count"], True)
        self.assertEqual(output.getvalue(), "direction,src,dst,cmd,count\nRX,00,c8,20,1\n")


if __name__ == "__main__":
    unittest.main()
