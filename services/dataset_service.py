"""Service layer for analyzing, searching, and viewing the Kaggle student CSV dataset.

Demonstrates:
- Standard library CSV streaming (csv.DictReader)
- Memory-efficient generators (yield) over 1,000,000 records
- JSON caching & exporting (json via utils.file_handler)
- Top-N / Bottom-N queries with heapq
- Exact streaming statistics & SHA-256 checksum verification
"""

from collections import Counter
import csv
from datetime import datetime
import hashlib
import heapq
import math
import os
from typing import Any, Iterator

from utils.exceptions import RecordNotFoundError, ValidationError
from utils.file_handler import DATA_DIR, append_log, load_json, save_json

RAW_DATASET_PATH = os.path.join(DATA_DIR, "raw", "student_performance.csv")
SUMMARY_FILENAME = "dataset_summary.json"
EXPORTS_DIR = os.path.join(DATA_DIR, "exports")

NUMERIC_FLOAT_COLUMNS = (
    "weekly_self_study_hours",
    "attendance_percentage",
    "class_participation",
    "total_score",
)
VALID_GRADES = ("A", "B", "C", "D", "F")


class KaggleDatasetService:
    """Streams and analyzes the preserved Kaggle CSV dataset in data/raw/."""

    def __init__(self, csv_path: str = RAW_DATASET_PATH) -> None:
        self.csv_path = csv_path

    def exists(self) -> bool:
        """Return True if the raw Kaggle CSV dataset is present."""
        return os.path.isfile(self.csv_path)

    def _require_dataset(self) -> None:
        if not self.exists():
            raise RecordNotFoundError(
                f"Kaggle dataset not found at '{self.csv_path}'. "
                "Place 'student_performance.csv' inside data/raw/."
            )

    def iter_records(self) -> Iterator[dict[str, Any]]:
        """Yield parsed row dictionaries one at a time using csv.DictReader."""
        self._require_dataset()
        with open(self.csv_path, mode="r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                try:
                    yield {
                        "student_id": int(row["student_id"]),
                        "weekly_self_study_hours": float(row["weekly_self_study_hours"]),
                        "attendance_percentage": float(row["attendance_percentage"]),
                        "class_participation": float(row["class_participation"]),
                        "total_score": float(row["total_score"]),
                        "grade": row["grade"].strip().upper(),
                    }
                except (KeyError, TypeError, ValueError):
                    # Skip malformed lines rather than crashing
                    continue

    def get_page(self, page: int = 1, page_size: int = 15) -> list[dict[str, Any]]:
        """Return a specific page of records using streaming iteration."""
        if page < 1 or page_size < 1:
            raise ValidationError("Page number and page size must be positive integers.")
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        rows: list[dict[str, Any]] = []
        for idx, record in enumerate(self.iter_records()):
            if idx < start_idx:
                continue
            if idx >= end_idx:
                break
            rows.append(record)
        return rows

    def search_by_id(self, student_id: int) -> dict[str, Any]:
        """Search the CSV for an exact student_id match, stopping as soon as found."""
        if student_id < 1:
            raise ValidationError("Dataset Student ID must be a positive integer.")
        for record in self.iter_records():
            if record["student_id"] == student_id:
                return record
        raise RecordNotFoundError(f"No record found in Kaggle dataset with student_id={student_id}.")

    def filter_records(
        self,
        grade: str | None = None,
        min_score: float | None = None,
        max_score: float | None = None,
        min_attendance: float | None = None,
        max_attendance: float | None = None,
        min_study_hours: float | None = None,
        limit: int = 20,
    ) -> tuple[list[dict[str, Any]], int]:
        """Stream-filter dataset records and return (sample_rows, total_matches)."""
        target_grade = grade.strip().upper() if grade else None
        if target_grade is not None and target_grade not in VALID_GRADES:
            raise ValidationError(f"Grade must be one of {VALID_GRADES}.")

        matches_sample: list[dict[str, Any]] = []
        total_matches = 0
        for record in self.iter_records():
            if target_grade is not None and record["grade"] != target_grade:
                continue
            if min_score is not None and record["total_score"] < min_score:
                continue
            if max_score is not None and record["total_score"] > max_score:
                continue
            if min_attendance is not None and record["attendance_percentage"] < min_attendance:
                continue
            if max_attendance is not None and record["attendance_percentage"] > max_attendance:
                continue
            if min_study_hours is not None and record["weekly_self_study_hours"] < min_study_hours:
                continue

            total_matches += 1
            if len(matches_sample) < limit:
                matches_sample.append(record)
        return matches_sample, total_matches

    def get_extreme_performers(self, count: int = 10, highest: bool = True) -> list[dict[str, Any]]:
        """Find top or bottom N students by total_score using heapq in a single pass."""
        if count < 1:
            raise ValidationError("Count must be at least 1.")
        # Tuple tie-breaker (-id or id) avoids comparing dicts when scores tie
        key_fn = (
            (lambda rec: (rec["total_score"], rec["attendance_percentage"], -rec["student_id"]))
            if highest
            else (lambda rec: (rec["total_score"], rec["attendance_percentage"], rec["student_id"]))
        )
        if highest:
            return heapq.nlargest(count, self.iter_records(), key=key_fn)
        return heapq.nsmallest(count, self.iter_records(), key=key_fn)

    def _compute_sha256(self) -> str:
        """Compute SHA-256 hash of the raw CSV in chunks for integrity tracking."""
        digest = hashlib.sha256()
        with open(self.csv_path, mode="rb") as raw_file:
            while chunk := raw_file.read(1024 * 1024):
                digest.update(chunk)
        return digest.hexdigest()

    @staticmethod
    def _pearson_corr(n: int, sx: float, sy: float, sx2: float, sy2: float, sxy: float) -> float:
        """Compute Pearson correlation coefficient from streaming sums."""
        if n <= 1:
            return 0.0
        numerator = (n * sxy) - (sx * sy)
        denom_left = (n * sx2) - (sx * sx)
        denom_right = (n * sy2) - (sy * sy)
        if denom_left <= 0 or denom_right <= 0:
            return 0.0
        return round(numerator / math.sqrt(denom_left * denom_right), 4)

    def analyze_and_cache_summary(self) -> dict[str, Any]:
        """Run a full single-pass analysis over the raw CSV and cache results to JSON."""
        self._require_dataset()
        file_size = os.path.getsize(self.csv_path)
        sha256_hash = self._compute_sha256()

        missing_counts: Counter[str] = Counter()
        int_counts: Counter[str] = Counter()
        float_counts: Counter[str] = Counter()
        non_empty_counts: Counter[str] = Counter()
        col_min: dict[str, float] = {}
        col_max: dict[str, float] = {}
        col_sum: dict[str, float] = {}

        grade_counts: Counter[str] = Counter()
        grade_sums: dict[str, dict[str, float]] = {}
        att_bands = {"below_75": 0, "75_to_89.9": 0, "90_to_100": 0}

        # Streaming accumulators for Pearson correlations with total_score
        corr_study = [0.0, 0.0, 0.0, 0.0, 0.0]   # sx, sy, sx2, sy2, sxy
        corr_att = [0.0, 0.0, 0.0, 0.0, 0.0]
        corr_part = [0.0, 0.0, 0.0, 0.0, 0.0]

        seen_min_id = None
        seen_max_id = None
        seen_ids: set[int] = set()
        duplicate_ids = 0
        row_count = 0
        columns: list[str] = []

        with open(self.csv_path, mode="r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            columns = list(reader.fieldnames or [])
            for row in reader:
                row_count += 1
                for col in columns:
                    raw = (row.get(col) or "").strip()
                    if raw == "" or raw.lower() in ("na", "null", "none", "nan"):
                        missing_counts[col] += 1
                        continue
                    non_empty_counts[col] += 1
                    try:
                        int(raw)
                        int_counts[col] += 1
                    except ValueError:
                        pass
                    try:
                        val = float(raw)
                        float_counts[col] += 1
                        col_sum[col] = col_sum.get(col, 0.0) + val
                        if col not in col_min or val < col_min[col]:
                            col_min[col] = val
                        if col not in col_max or val > col_max[col]:
                            col_max[col] = val
                    except ValueError:
                        pass

                try:
                    sid = int(row["student_id"])
                    study = float(row["weekly_self_study_hours"])
                    att = float(row["attendance_percentage"])
                    part = float(row["class_participation"])
                    score = float(row["total_score"])
                    grade = row["grade"].strip().upper()
                except (KeyError, TypeError, ValueError):
                    continue

                if sid in seen_ids:
                    duplicate_ids += 1
                else:
                    seen_ids.add(sid)
                if seen_min_id is None or sid < seen_min_id:
                    seen_min_id = sid
                if seen_max_id is None or sid > seen_max_id:
                    seen_max_id = sid

                grade_counts[grade] += 1
                gstats = grade_sums.setdefault(
                    grade, {"score": 0.0, "study": 0.0, "att": 0.0, "part": 0.0}
                )
                gstats["score"] += score
                gstats["study"] += study
                gstats["att"] += att
                gstats["part"] += part

                if att < 75.0:
                    att_bands["below_75"] += 1
                elif att < 90.0:
                    att_bands["75_to_89.9"] += 1
                else:
                    att_bands["90_to_100"] += 1

                for acc, x in ((corr_study, study), (corr_att, att), (corr_part, part)):
                    acc[0] += x
                    acc[1] += score
                    acc[2] += x * x
                    acc[3] += score * score
                    acc[4] += x * score

        column_profile: dict[str, dict[str, Any]] = {}
        for col in columns:
            ne = non_empty_counts[col]
            if ne > 0 and int_counts[col] == ne:
                dtype = "int"
            elif ne > 0 and float_counts[col] == ne:
                dtype = "float"
            else:
                dtype = "str"
            info: dict[str, Any] = {
                "data_type": dtype,
                "non_empty": ne,
                "missing": missing_counts[col],
            }
            if dtype in ("int", "float") and float_counts[col] > 0:
                info["min"] = round(col_min[col], 2)
                info["max"] = round(col_max[col], 2)
                info["mean"] = round(col_sum[col] / float_counts[col], 2)
            column_profile[col] = info

        grade_breakdown: dict[str, dict[str, Any]] = {}
        for grade in sorted(grade_counts.keys()):
            cnt = grade_counts[grade]
            gs = grade_sums[grade]
            grade_breakdown[grade] = {
                "count": cnt,
                "percentage": round((cnt / row_count) * 100.0, 2) if row_count else 0.0,
                "avg_score": round(gs["score"] / cnt, 2),
                "avg_study_hours": round(gs["study"] / cnt, 2),
                "avg_attendance": round(gs["att"] / cnt, 2),
                "avg_participation": round(gs["part"] / cnt, 2),
            }

        summary = {
            "dataset_file": "data/raw/student_performance.csv",
            "file_size_bytes": file_size,
            "file_size_mb": round(file_size / (1024 * 1024), 2),
            "sha256": sha256_hash,
            "total_rows": row_count,
            "column_count": len(columns),
            "columns": column_profile,
            "duplicate_student_ids": duplicate_ids,
            "id_range": {"min": seen_min_id, "max": seen_max_id},
            "grade_distribution": grade_breakdown,
            "attendance_bands": att_bands,
            "correlations_with_total_score": {
                "weekly_self_study_hours": self._pearson_corr(row_count, *corr_study),
                "attendance_percentage": self._pearson_corr(row_count, *corr_att),
                "class_participation": self._pearson_corr(row_count, *corr_part),
            },
            "generated_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        save_json(SUMMARY_FILENAME, summary)
        append_log(f"Analyzed Kaggle dataset ({row_count:,} rows) and cached {SUMMARY_FILENAME}.")
        return summary

    def load_summary(self) -> dict[str, Any]:
        """Load cached dataset summary JSON, computing it if missing."""
        summary = load_json(SUMMARY_FILENAME, default={}, expected_type=dict)
        if not summary or "total_rows" not in summary:
            return self.analyze_and_cache_summary()
        return summary

    def export_records_to_json(self, records: list[dict[str, Any]], label: str = "export") -> str:
        """Export a list of dataset records into data/exports/<label>_<timestamp>.json."""
        os.makedirs(EXPORTS_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_label = "".join(ch if ch.isalnum() or ch in ("_", "-") else "_" for ch in label).strip("_") or "export"
        filename = f"{safe_label}_{timestamp}.json"
        rel_path = os.path.join("exports", filename)
        save_json(rel_path, {
            "source": "data/raw/student_performance.csv",
            "exported_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "record_count": len(records),
            "records": records,
        })
        append_log(f"Exported {len(records)} Kaggle record(s) to data/{rel_path}")
        return os.path.join(EXPORTS_DIR, filename)
