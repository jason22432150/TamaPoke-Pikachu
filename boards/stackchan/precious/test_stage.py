"""Entry contract: new target must not stage Waveshare destructive operations."""
from pathlib import Path
import subprocess,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[3]
class Stage(unittest.TestCase):
    def test_board_target(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"TamaPoke"
            p=subprocess.run([sys.executable,str(ROOT/"tools/stage_precious.py"),sys.argv_up,str(out)],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            code=(out/"TamaPoke.ino").read_text()
            self.assertIn("preciousBoardStart",code)
            self.assertNotIn("new Arduino_ESP32QSPI",code)
            self.assertNotIn("touch.getPoint",code)
            self.assertNotIn("Serial.readStringUntil",code)
            self.assertFalse((out/"atualiza.cpp").exists())
            self.assertFalse((out/"usbdisco.cpp").exists())
            self.assertEqual((out/"partitions.csv").read_bytes(),(ROOT/"boards/stackchan/partitions.csv").read_bytes())
            for feature in ("dupla_ui.ino","battle_ui.ino","capture.ino","aventura.ino","aventura_ativ.ino","troca_ui.ino","gyms.h","mina.cpp"):
                self.assertTrue((out/feature).exists(),feature)
if __name__=="__main__":
    sys.argv_up=sys.argv.pop(1)
    unittest.main()
