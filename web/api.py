"""API Route Dispatcher and Endpoint Handlers for Disk Scheduling Visualiser.

Routes incoming HTTP requests to core disk scheduling algorithms, handles schema
validation, and translates custom domain exceptions to HTTP 400 JSON errors.
"""

from pathlib import Path
from typing import Any, Dict, Optional

from core.bash_bridge import run_script
from core.disk_scheduling import DISK_ALGORITHMS, compare_all_disk, run_disk_simulation
from core.report import generate_full_report, parse_sample_dataset
from core.validators import OSRMError

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_meta() -> Dict[str, Any]:
    """Retrieve metadata on available disk scheduling algorithms, defaults, and limits."""
    return {
        "modules": {
            "disk": {
                "algorithms": list(DISK_ALGORITHMS.keys()),
                "default_algorithm": "FCFS",
                "defaults": {
                    "head": 53,
                    "size": 200,
                    "direction": "left",
                    "ms_per_cyl": 1.0,
                    "count_jump": True,
                },
                "limits": {
                    "max_cylinders": 1000000,
                    "max_requests": 500,
                }
            }
        }
    }


def get_samples(module: str) -> Dict[str, Any]:
    """Retrieve parsed sample and large datasets for disk scheduling."""
    mod_clean = module.strip().lower()
    if mod_clean != "disk":
        raise OSRMError(f"Unknown sample module '{module}'. Valid: disk.", field="module")

    data_dir = PROJECT_ROOT / "data"
    sample_file = data_dir / "sample_disk.txt"
    large_file = data_dir / "large_disk.txt"

    sample_data = parse_sample_dataset(sample_file) if sample_file.exists() else {}
    large_data = parse_sample_dataset(large_file) if large_file.exists() else {}

    return {
        "module": "disk",
        "sample": sample_data,
        "large": large_data,
    }


def get_summary() -> Dict[str, Any]:
    """Return executive disk scheduling summary metrics on the sample benchmark dataset."""
    data_dir = PROJECT_ROOT / "data"
    disk_data = parse_sample_dataset(data_dir / "sample_disk.txt")
    ms_per_cyl = disk_data.get("ms_per_cyl", 1.0)
    direction = disk_data.get("direction", "left")

    disk_comp = compare_all_disk(
        requests=disk_data["requests"],
        head=disk_data["head"],
        size=disk_data["size"],
        direction=direction,
        count_jump=True,
        ms_per_cyl=ms_per_cyl,
    )

    best_disk_alg = disk_comp["best_algorithms"][0]
    best_disk_res = disk_comp["results"][best_disk_alg]
    sorted_algs = sorted(disk_comp["results"].items(), key=lambda kv: kv[1]["total_movement"])
    worst_alg, worst_res = sorted_algs[-1]
    improvement_pct = round(
        (worst_res["total_movement"] - best_disk_res["total_movement"])
        / max(1, worst_res["total_movement"])
        * 100.0,
        1,
    )

    return {
        "disk": {
            "best_algorithm": best_disk_alg,
            "best_algorithms": disk_comp["best_algorithms"],
            "headline_value": best_disk_res["total_movement"],
            "total_movement": best_disk_res["total_movement"],
            "avg_seek": best_disk_res["avg_seek"],
            "seek_time_ms": best_disk_res["seek_time_ms"],
            "ms_per_cyl": ms_per_cyl,
            "unit": "cyl",
            "caption": f"Avg seek {best_disk_res['avg_seek']} cyl · Seek time {best_disk_res['seek_time_ms']} ms",
            "worst_algorithm": worst_alg,
            "worst_movement": worst_res["total_movement"],
            "improvement_pct": improvement_pct,
            "requests": disk_data["requests"],
            "request_count": len(disk_data["requests"]),
            "head": disk_data["head"],
            "size": disk_data["size"],
            "direction": direction,
            "sequence": best_disk_res["sequence"],
            "steps": best_disk_res["steps"],
            "all_movements": {k: v["total_movement"] for k, v in disk_comp["results"].items()},
            "all_avg_seeks": {k: v["avg_seek"] for k, v in disk_comp["results"].items()},
            "all_seek_times": {k: v["seek_time_ms"] for k, v in disk_comp["results"].items()},
            "results": disk_comp["results"],
            "analysis": disk_comp["analysis"],
        }
    }


def handle_disk_run(body: Dict[str, Any]) -> Dict[str, Any]:
    requests = body.get("requests")
    head = body.get("head")
    size = body.get("size")
    direction = body.get("direction", "left")
    algorithm = body.get("algorithm", "FCFS")
    count_jump = bool(body.get("count_jump", True))
    ms_per_cyl = body.get("ms_per_cyl", 1.0)

    res = run_disk_simulation(
        requests=requests,
        head=head,
        size=size,
        direction=direction,
        algorithm=algorithm,
        count_jump=count_jump,
        ms_per_cyl=ms_per_cyl,
    )
    return res.to_dict()


def handle_disk_compare(body: Dict[str, Any]) -> Dict[str, Any]:
    requests = body.get("requests")
    head = body.get("head")
    size = body.get("size")
    direction = body.get("direction", "left")
    count_jump = bool(body.get("count_jump", True))
    ms_per_cyl = body.get("ms_per_cyl", 1.0)

    return compare_all_disk(
        requests=requests,
        head=head,
        size=size,
        direction=direction,
        count_jump=count_jump,
        ms_per_cyl=ms_per_cyl,
    )


def handle_report_generate(body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    scale = "large"
    if body and "dataset" in body:
        scale = str(body["dataset"]).strip().lower()
    path, md = generate_full_report(scale)
    return {
        "report_path": str(path),
        "markdown": md,
        "dataset": scale,
    }


def handle_logs_summary(body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    res = run_script("collect_logs.sh")
    return {
        "stdout": res["stdout"],
        "stderr": res["stderr"],
        "return_code": res["return_code"],
        "success": res["success"],
    }


def handle_sysinfo(body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    res = run_script("sysinfo.sh")
    return {
        "stdout": res["stdout"],
        "stderr": res["stderr"],
        "return_code": res["return_code"],
        "success": res["success"],
    }


def handle_tests_run(body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    res = run_script("run_tests.sh", timeout_sec=60)
    return {
        "stdout": res["stdout"],
        "stderr": res["stderr"],
        "return_code": res["return_code"],
        "success": res["success"],
        "passed": (res["return_code"] == 0),
    }
