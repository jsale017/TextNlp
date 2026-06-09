
# I failed to find a way to read these files so i just pulled from huggingface
import s3fs                                               # ← add this
from datatrove.executor.local import LocalPipelineExecutor
from datatrove.pipeline.extractors import Trafilatura
from datatrove.pipeline.filters import LanguageFilter, URLFilter
from datatrove.pipeline.readers import WarcReader
from datatrove.pipeline.writers.jsonl import JsonlWriter
from datatrove.io import get_datafolder
from pathlib import Path

CRAWL = "CC-MAIN-2026-17"
BASE_DIR = Path(__file__).parent
# # MEMO_LIMIT = "4G"
# MAIN_OUTPUT_PATH = f"commonCrawl/data/{CRAWL}"
# FILTERING_OUTPUT_PATH = f"{MAIN_OUTPUT_PATH}/base_processing"
FILTERING_OUTPUT_PATH = BASE_DIR / "commonCrawl" / "data" / CRAWL


def processing():
    anon_fs = s3fs.S3FileSystem(anon=True)

    executor = LocalPipelineExecutor(
        pipeline=[
            WarcReader(
                get_datafolder((
                    f"s3://commoncrawl/crawl-data/{CRAWL}/",
                    anon_fs,
                )),
                glob_pattern="segments/*/warc/*.warc.gz",
                default_metadata={"crawl": CRAWL},
            ),
            URLFilter(
                exclusion_writer=JsonlWriter(f"{FILTERING_OUTPUT_PATH}/removed/1_url/")
            ),
            Trafilatura(favour_precision=True),
            LanguageFilter(
                exclusion_writer=JsonlWriter(f"{FILTERING_OUTPUT_PATH}/2_non_english/")
            ),
            JsonlWriter(f"{FILTERING_OUTPUT_PATH}/output"),
        ],
        tasks=1,
        workers=1,
        logging_dir=f"{FILTERING_OUTPUT_PATH}/logs",
    )
    executor.run()

if __name__ == "__main__":
    processing()
