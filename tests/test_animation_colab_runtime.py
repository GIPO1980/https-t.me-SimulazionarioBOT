import ast
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "assets/animation/notebooks/SIMULazionario_Character_Animation_Colab.ipynb"


class ColabRuntimeAutomationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        cls.cells = [
            "".join(cell.get("source", [])) if isinstance(cell.get("source", []), list)
            else str(cell.get("source", ""))
            for cell in cls.notebook["cells"]
        ]

    def test_notebook_does_not_pin_a_specific_gpu_model(self):
        metadata = self.notebook.get("metadata", {})
        self.assertNotIn("gpuType", metadata)
        self.assertNotIn("gpuType", metadata.get("colab", {}))
        self.assertEqual(metadata.get("accelerator"), "GPU")

    def test_gpu_is_optional_and_any_available_nvidia_gpu_is_accepted(self):
        detect = self.cells[2]
        self.assertIn("GPU_AVAILABLE", detect)
        self.assertIn("nessun vincolo sul modello T4", detect)
        self.assertNotIn("raise RuntimeError", detect)
        self.assertIn("if GPU_AVAILABLE:", self.cells[6])
        self.assertIn("if GPU_AVAILABLE:", self.cells[7])
        self.assertIn("if not GPU_AVAILABLE:", self.cells[8])
        self.assertIn("PREPARAZIONE PARZIALE", self.cells[8])
        self.assertNotIn("T4 GPU", self.cells[8])

    def test_python_cells_are_syntactically_valid(self):
        for index, cell in enumerate(self.notebook["cells"]):
            if cell.get("cell_type") != "code" or index == 1:  # cell 1 contains the Colab !pip magic
                continue
            source = self.cells[index]
            try:
                ast.parse(source)
            except SyntaxError as exc:
                self.fail(f"Syntax error in Colab cell {index}: {exc}")

    def test_drive_connection_is_checked_and_reused(self):
        drive_cell = self.cells[4]
        self.assertIn("drive_is_ready()", drive_cell)
        self.assertIn("drive_probe()", drive_cell)
        self.assertIn("drive.mount(", drive_cell)
        self.assertIn("force_remount", drive_cell)

    def test_precompressed_disclaimer_is_reused_before_reencoding(self):
        disclaimer_cell = self.cells[10]
        self.assertIn("disclaimer_laboratorio_definitivo_360p.mp4", disclaimer_cell)
        self.assertIn("shutil.copy2(DISCLAIMER_PRECOMPRESSED", disclaimer_cell)
        self.assertIn("else:", disclaimer_cell)


if __name__ == "__main__":
    unittest.main()
