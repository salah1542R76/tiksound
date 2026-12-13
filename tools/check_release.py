"""Run TikWave checks in separate pytest processes so sync Playwright has one event loop."""
from argparse import ArgumentParser
import os
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser = ArgumentParser()
    parser.add_argument("--jobs", type=int, default=1, help="pytest-xdist workers per suite")
    parser.add_argument("--shots", type=Path, help="optional directory for Chrome screenshots")
    parser.add_argument("--smoke", action="store_true", help="run only the focused release checks")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    env = dict(os.environ, PYTHONUTF8="1")
    if not env.get("CHROME_BIN"):
        for path in [shutil.which("google-chrome"), shutil.which("chromium"),
                     r"C:\Program Files\Google\Chrome\Application\chrome.exe"]:
            if path and Path(path).exists():
                env["CHROME_BIN"] = path
                break
        else:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                env["CHROME_BIN"] = pw.chromium.executable_path
    if not Path(env["CHROME_BIN"]).is_file():
        parser.error("Configure CHROME_BIN ou installe Chromium avec python -m playwright install chromium")
    suites = (["tests/test_release51.py", "tests/e2e_imports.py"] if args.smoke else [
        "tests", "tests/e2e_front.py", "tests/e2e_v2.py", "tests/e2e_theme_shop.py", "tests/e2e_imports.py"])
    if args.shots:
        env["TIKWAVE_SHOTS"] = str(args.shots.resolve())
        suites.append("tests/check_views.py")
    extra = ["-n", str(args.jobs)] if args.jobs > 1 else []
    for suite in suites:
        print(f"\nTikWave / {suite}", flush=True)
        result = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=short", *extra, suite],
                                cwd=root, env=env)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
