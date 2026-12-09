"""Local gate, run by the pre-push hook in place of GitHub Actions. Exits non-zero at the first failing step."""
import glob
import subprocess
import sys

PY = sys.executable
NOTEBOOK = (
    "import nbformat; from nbclient import NotebookClient; "
    "n=nbformat.read('Ball Knowledge.ipynb',as_version=4); "
    "NotebookClient(n,timeout=180,kernel_name='python3').execute()"
)
STEPS = [
    ["node", "--test", *sorted(glob.glob("tests/engine/*.test.mjs"))],
    [PY, "-m", "unittest", "discover", "-s", "tests", "-p", "test_pipeline.py", "-v"],
    [PY, "-m", "unittest", "discover", "-s", "tests", "-p", "test_wikidata.py", "-v"],
    [PY, "-m", "pytest", "tests/test_calibration.py", "-q", "-p", "no:cacheprovider"],
    [PY, "-c", NOTEBOOK],
]

for s in STEPS:
    print("gate:", " ".join(s), flush=True)
    if subprocess.run(s, check=False).returncode:
        sys.exit(f"gate failed: {' '.join(s)}")
print("gate passed")
