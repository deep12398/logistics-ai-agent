import subprocess
import sys


def test_main_version_exits_before_env_check():
    result = subprocess.run(
        [sys.executable, "main.py", "--version"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert result.stdout.strip() == "0.1.0"
    assert result.stderr == ""
