import subprocess
import sys


def test_import_does_not_load_narwhals():
    # narwhals is a required dependency, but the data layer imports it lazily so that
    # `import great_tables` stays cheap
    code = "import sys, great_tables; assert 'narwhals' not in sys.modules"
    subprocess.run([sys.executable, "-c", code], check=True)
