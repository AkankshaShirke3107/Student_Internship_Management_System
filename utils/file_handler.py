"""File handling utilities for JSON persistence and text activity logging.

Demonstrates:
- File handling modes: read ('r'), write ('w'), append ('a')
- JSON file operations (json.load / json.dump)
- Exception handling with try, except, else, finally
- Date and time formatting with datetime
- Graceful handling of missing or corrupted data files
"""

from datetime import datetime
import json
import os
from typing import Any

# Project root directory derived from this file's location
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOG_FILE = os.path.join(DATA_DIR, "activity.log")


def ensure_data_dir() -> None:
    """Create the data directory if it does not already exist."""
    os.makedirs(DATA_DIR, exist_ok=True)


def get_data_path(filename: str) -> str:
    """Return the full path to a file inside the data/ directory."""
    ensure_data_dir()
    return os.path.join(DATA_DIR, filename)


def append_log(message: str, level: str = "INFO") -> None:
    """Append a timestamped log entry to data/activity.log using append ('a') mode."""
    ensure_data_dir()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] [{level.upper()}] {message}\n"
    try:
        with open(LOG_FILE, mode="a", encoding="utf-8") as log_file:
            log_file.write(log_line)
    except OSError:
        # Logging should never crash the main application
        pass


def read_log(last_n: int = 15) -> list[str]:
    """Read the most recent log lines from data/activity.log using read ('r') mode."""
    lines: list[str] = []
    file_handle = None
    try:
        file_handle = open(LOG_FILE, mode="r", encoding="utf-8")
        all_lines = file_handle.readlines()
    except FileNotFoundError:
        return []
    except OSError as error:
        print(f"[Warning] Could not read activity log: {error}")
        return []
    else:
        # Use negative slicing to return only the most recent entries
        lines = [line.rstrip("\n") for line in all_lines[-last_n:]]
    finally:
        if file_handle is not None:
            file_handle.close()
    return lines


def load_json(filename: str, default: Any = None, expected_type: type | None = None) -> Any:
    """Load JSON data from data/<filename>, handling missing or corrupted files safely.

    If the file is missing, returns `default` (or an empty list if None).
    If the file contains invalid JSON or unexpected data type, backs up the corrupt
    file so it is not overwritten silently, logs a warning, and returns `default`.
    """
    if default is None:
        default = []

    filepath = get_data_path(filename)
    try:
        with open(filepath, mode="r", encoding="utf-8") as json_file:
            data = json.load(json_file)
    except FileNotFoundError:
        append_log(f"Data file '{filename}' not found. Starting with default empty data.", "WARN")
        return _copy_default(default)
    except json.JSONDecodeError as error:
        _backup_corrupt_file(filepath, filename)
        print(f"[Warning] '{filename}' is corrupted ({error.msg}). A backup was saved; starting fresh.")
        append_log(f"Corrupted JSON in '{filename}': {error}", "ERROR")
        return _copy_default(default)
    except OSError as error:
        print(f"[Warning] Could not read '{filename}': {error}")
        append_log(f"OS error reading '{filename}': {error}", "ERROR")
        return _copy_default(default)
    else:
        if expected_type is not None and not isinstance(data, expected_type):
            _backup_corrupt_file(filepath, filename)
            print(f"[Warning] '{filename}' had unexpected format. A backup was saved; starting fresh.")
            append_log(f"Unexpected root type in '{filename}': {type(data).__name__}", "ERROR")
            return _copy_default(default)
        return data


def save_json(filename: str, data: Any) -> bool:
    """Write JSON data safely to data/<filename> using write ('w') mode.

    Writes to a temporary file first and then replaces the target file to reduce
    the risk of leaving behind a half-written JSON file if interrupted.
    """
    filepath = get_data_path(filename)
    temp_path = f"{filepath}.tmp"
    success = False
    try:
        with open(temp_path, mode="w", encoding="utf-8") as temp_file:
            json.dump(data, temp_file, indent=4, ensure_ascii=False)
        os.replace(temp_path, filepath)
    except (TypeError, ValueError) as error:
        print(f"[Error] Failed to serialize data for '{filename}': {error}")
        append_log(f"Serialization error saving '{filename}': {error}", "ERROR")
    except OSError as error:
        print(f"[Error] Failed to save '{filename}': {error}")
        append_log(f"OS error saving '{filename}': {error}", "ERROR")
    else:
        success = True
    finally:
        # Clean up temp file if replace failed
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
    return success


def get_storage_status(filenames: tuple[str, ...]) -> list[dict[str, Any]]:
    """Return file size and last modified timestamp details for data files."""
    status_list: list[dict[str, Any]] = []
    for name in filenames:
        path = get_data_path(name)
        if os.path.exists(path):
            stat = os.stat(path)
            modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            status_list.append({
                "filename": name,
                "exists": True,
                "size_bytes": stat.st_size,
                "last_modified": modified,
            })
        else:
            status_list.append({
                "filename": name,
                "exists": False,
                "size_bytes": 0,
                "last_modified": "Not created yet",
            })
    return status_list


def _backup_corrupt_file(filepath: str, filename: str) -> None:
    """Rename a corrupted JSON file with a timestamp so data can be inspected later."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{filepath}.corrupt_{timestamp}"
    try:
        os.replace(filepath, backup_path)
        append_log(f"Backed up corrupted '{filename}' to '{os.path.basename(backup_path)}'", "WARN")
    except OSError:
        pass


def _copy_default(default: Any) -> Any:
    """Return a shallow copy of mutable default containers."""
    if isinstance(default, list):
        return default.copy()
    if isinstance(default, dict):
        return default.copy()
    return default
