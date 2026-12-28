
from pathlib import Path
import logging
import subprocess
import sys
import time
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
LOG_DIR = PROJECT_ROOT / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "pipeline_runner.log",
            encoding="utf-8",
        ),
        logging.StreamHandler(),
    ],
    force=True,
)

logger = logging.getLogger("NorthStarRetailRunner")


def run_stage(stage_name, script_path):
    logger.info("STAGE STARTED | %s", stage_name)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_ROOT,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"{stage_name} failed with exit code "
            f"{result.returncode}"
        )

    logger.info("STAGE PASSED | %s", stage_name)


def main():
    run_id = datetime.now().astimezone().strftime("%Y%m%d_%H%M%S")
    start_time = time.time()

    logger.info("PIPELINE STARTED | run_id=%s", run_id)

    try:
        run_stage(
            "CURATION",
            SCRIPTS_DIR / "pyspark_curate_retail.py",
        )

        run_stage(
            "DATA QUALITY VALIDATION",
            SCRIPTS_DIR / "validate_curated_retail.py",
        )

        duration = round(time.time() - start_time, 2)

        logger.info(
            "PIPELINE STATUS=SUCCESS | run_id=%s | "
            "duration_seconds=%s",
            run_id,
            duration,
        )

    except Exception:
        duration = round(time.time() - start_time, 2)

        logger.exception(
            "PIPELINE STATUS=FAILED | run_id=%s | "
            "duration_seconds=%s",
            run_id,
            duration,
        )

        raise SystemExit(1)


if __name__ == "__main__":
    main()
