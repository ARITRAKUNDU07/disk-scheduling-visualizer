"""Terminal CLI Menu and Text-Based Interface for Disk Scheduling Visualiser.

Provides interactive ANSI-colored terminal navigation, step traces, and comparison
tables for all 6 disk scheduling algorithms (FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK).
"""

from pathlib import Path
from typing import Optional

from core.bash_bridge import run_script
from core.disk_scheduling import DISK_ALGORITHMS, compare_all_disk, run_disk_simulation
from core.logger import log_event
from core.report import generate_full_report, parse_sample_dataset
from core.validators import OSRMError

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ANSI Colors
CLR_RESET = "\033[0m"
CLR_BOLD = "\033[1m"
CLR_BLUE = "\033[94m"
CLR_CYAN = "\033[96m"
CLR_GREEN = "\033[92m"
CLR_YELLOW = "\033[93m"
CLR_RED = "\033[91m"


def print_header(title: str) -> None:
    print(f"\n{CLR_BOLD}{CLR_BLUE}=================================================================={CLR_RESET}")
    print(f"{CLR_BOLD}{CLR_CYAN}  {title.center(62)}{CLR_RESET}")
    print(f"{CLR_BOLD}{CLR_BLUE}=================================================================={CLR_RESET}")


def get_input(prompt: str, default: Optional[str] = None) -> str:
    """Prompt user for input with EOF and Ctrl+C guards."""
    try:
        suffix = f" [{default}]" if default else ""
        raw = input(f"{CLR_BOLD}{prompt}{suffix}: {CLR_RESET}").strip()
        if not raw and default is not None:
            return default
        return raw
    except (KeyboardInterrupt, EOFError):
        print(f"\n{CLR_YELLOW}[Operation cancelled by user]{CLR_RESET}")
        return ""


def run_cli_menu() -> None:
    """Main interactive terminal loop focused on Disk Scheduling."""
    log_event("cli", "Starting Disk Scheduling Visualiser Terminal Interface")

    data_dir = PROJECT_ROOT / "data"
    sample = parse_sample_dataset(data_dir / "sample_disk.txt")
    requests = sample["requests"]
    head = sample["head"]
    size = sample["size"]
    direction = sample.get("direction", "left")
    count_jump = True
    ms_per_cyl = sample.get("ms_per_cyl", 1.0)

    while True:
        print_header("DISK SCHEDULING VISUALISER (CLI)")
        print(f"Current State: Head={head}, Cylinders=0..{size - 1}, Dir={direction.upper()}, Rate={ms_per_cyl} ms/cyl")
        print(f"Queue ({len(requests)}): {requests}")
        print("------------------------------------------------------------------")
        print(" 1. Run Single Algorithm (FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK)")
        print(" 2. Compare All 6 Algorithms")
        print(" 3. Load Sample Benchmark Dataset (8 requests)")
        print(" 4. Load Large Benchmark Dataset (16 requests)")
        print(" 5. Manual Parameter Input")
        print(" 6. Toggle Return Jump Counting (Currently: " + ("ON" if count_jump else "OFF") + ")")
        print(" 7. Generate Markdown Report (with Matplotlib PNG)")
        print(" 8. Run Verification Test Suite")
        print(" 9. Launch Web Visualiser (Browser Interface)")
        print(" 0. Exit")
        print("------------------------------------------------------------------")
        choice = get_input("Enter choice [0-9]", "1")

        if choice in ("0", "exit", "quit", "q"):
            print(f"\n{CLR_GREEN}Exiting Disk Scheduling Visualiser.{CLR_RESET}")
            log_event("cli", "Terminal Menu Exited")
            break

        elif choice == "1":
            print("\nAvailable Algorithms:")
            algs = list(DISK_ALGORITHMS.keys())
            for idx, a in enumerate(algs, 1):
                print(f"  {idx}. {a}")
            a_idx = get_input("Choose Algorithm [1-6]", "1")
            try:
                selected_alg = algs[int(a_idx) - 1]
                res = run_disk_simulation(
                    requests, head, size, direction, selected_alg, count_jump, ms_per_cyl
                )
                print(f"\n{CLR_BOLD}{CLR_GREEN}>>> RESULTS FOR {selected_alg} <<<{CLR_RESET}")
                print(f"Service Sequence : {' -> '.join(str(c) for c in res.sequence)}")
                print(f"Total Movement   : {res.total_movement} cylinders")
                print(f"Average Seek     : {res.avg_seek} cylinders")
                print(f"Seek Time Delay  : {res.seek_time_ms} ms")
                print("\nStep-by-step Trace:")
                for st in res.trace:
                    print(f"  {st}")
                log_event("cli_disk", f"Ran {selected_alg}: total={res.total_movement}")
            except (ValueError, IndexError, OSRMError) as exc:
                print(f"{CLR_RED}Error: {getattr(exc, 'message', str(exc))}{CLR_RESET}")
            get_input("\nPress Enter to continue")

        elif choice == "2":
            try:
                comp = compare_all_disk(requests, head, size, direction, count_jump, ms_per_cyl)
                print(f"\n{CLR_BOLD}{CLR_GREEN}=== DISK SCHEDULING COMPARISON MATRIX ==={CLR_RESET}")
                print(f"{'Algorithm':<10} | {'Movement (cyl)':<15} | {'Avg Seek':<10} | {'Seek Time':<12}")
                print("-" * 55)
                for alg, res in comp["results"].items():
                    is_best = alg in comp["best_algorithms"]
                    star = f" {CLR_GREEN}★ BEST{CLR_RESET}" if is_best else ""
                    print(f"{alg:<10} | {res['total_movement']:<15} | {res['avg_seek']:<10} | {res['seek_time_ms']} ms{star}")
                print("-" * 55)
                print(f"\n{CLR_CYAN}{comp['analysis']}{CLR_RESET}")
                log_event("cli_disk", f"Compared all: best={comp['best_algorithms']}")
            except OSRMError as exc:
                print(f"{CLR_RED}Error: {exc.message}{CLR_RESET}")
            get_input("\nPress Enter to continue")

        elif choice == "3":
            sample = parse_sample_dataset(data_dir / "sample_disk.txt")
            requests, head, size = sample["requests"], sample["head"], sample["size"]
            direction = sample.get("direction", "left")
            ms_per_cyl = sample.get("ms_per_cyl", 1.0)
            print(f"{CLR_GREEN}Loaded Sample Dataset.{CLR_RESET}")

        elif choice == "4":
            large = parse_sample_dataset(data_dir / "large_disk.txt")
            requests, head, size = large["requests"], large["head"], large["size"]
            direction = large.get("direction", "right")
            ms_per_cyl = large.get("ms_per_cyl", 0.8)
            print(f"{CLR_GREEN}Loaded Large Dataset.{CLR_RESET}")

        elif choice == "5":
            q_str = get_input("Enter cylinder requests (comma separated)", ",".join(str(x) for x in requests))
            h_str = get_input("Enter initial head position", str(head))
            s_str = get_input("Enter disk size (total cylinders)", str(size))
            d_str = get_input("Enter initial direction (left/right)", direction)
            try:
                reqs = [int(x.strip()) for x in q_str.split(",") if x.strip()]
                head = int(h_str)
                size = int(s_str)
                direction = d_str.strip().lower()
                requests = reqs
                print(f"{CLR_GREEN}Parameters updated successfully.{CLR_RESET}")
            except ValueError:
                print(f"{CLR_RED}Invalid numeric entry. Parameters unchanged.{CLR_RESET}")

        elif choice == "6":
            count_jump = not count_jump
            print(f"Count return jump is now: {count_jump}")

        elif choice == "7":
            scale = get_input("Select dataset scale ('sample' or 'large')", "large").strip().lower()
            if scale not in ("sample", "large"):
                scale = "large"
            try:
                path, _ = generate_full_report(scale)
                print(f"{CLR_GREEN}Report compiled successfully: {path}{CLR_RESET}")
            except Exception as exc:
                print(f"{CLR_RED}Report generation error: {exc}{CLR_RESET}")
            get_input("\nPress Enter to continue")

        elif choice == "8":
            print_header("RUNNING AUTOMATED VERIFICATION TEST SUITE")
            res = run_script("run_tests.sh", timeout_sec=60)
            print(res["stdout"])
            get_input("Press Enter to continue")

        elif choice == "9":
            from web.server import run_web_server
            port_str = get_input("Enter Web Server Port", "8080")
            try:
                port = int(port_str)
                run_web_server(port=port)
            except ValueError:
                print(f"{CLR_RED}Invalid port number.{CLR_RESET}")

        else:
            print(f"{CLR_YELLOW}Invalid choice '{choice}'. Please enter a number between 0 and 9.{CLR_RESET}")
