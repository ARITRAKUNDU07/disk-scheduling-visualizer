"""Input Validation and Custom Exceptions for Disk Scheduling Visualiser.

Defines custom domain exceptions with field-level attribution and comprehensive
defensive validators for disk scheduling simulations.
"""

from typing import Any, Dict, List, Optional, Tuple


class OSRMError(Exception):
    """Base exception class for all simulation validation errors."""

    def __init__(self, message: str, field: Optional[str] = None):
        super().__init__(message)
        self.message = message
        self.field = field or "unknown"

    def to_dict(self) -> Dict[str, str]:
        """Convert exception to dictionary representation for API serialization."""
        return {"error": self.message, "field": self.field}


class InvalidInputError(OSRMError):
    """Raised when an input value violates type constraints or expected syntax."""
    pass


class OutOfRangeError(OSRMError):
    """Raised when an input value falls outside valid operational bounds."""
    pass


class EmptyInputError(OSRMError):
    """Raised when a mandatory collection, list, or queue is empty."""
    pass


class FileFormatError(OSRMError):
    """Raised when a dataset file fails schema parsing or contains corrupted lines."""
    pass


# -----------------------------------------------------------------------------
# Disk Scheduling Validators
# -----------------------------------------------------------------------------

def validate_disk_input(
    requests: Any,
    head: Any,
    size: Any,
    direction: Any = "left",
    ms_per_cyl: Any = 1.0,
    algorithm: Optional[str] = None,
    allowed_algorithms: Optional[List[str]] = None,
) -> Tuple[List[int], int, int, str, float]:
    """Validate and sanitize parameters for disk scheduling simulations.

    Returns:
        Tuple of (clean_requests, clean_head, clean_size, clean_direction, clean_ms_per_cyl)
    Raises:
        InvalidInputError, OutOfRangeError, EmptyInputError
    """
    # 1. Disk Size
    if not isinstance(size, (int, float)) or isinstance(size, bool):
        try:
            size = int(size)
        except (ValueError, TypeError):
            raise InvalidInputError("Disk size must be a positive integer.", field="size")
    size = int(size)
    if size < 2 or size > 1_000_000:
        raise OutOfRangeError("Disk size must be between 2 and 1,000,000 cylinders.", field="size")

    # 2. Initial Head Position
    if not isinstance(head, (int, float)) or isinstance(head, bool):
        try:
            head = int(head)
        except (ValueError, TypeError):
            raise InvalidInputError("Initial head position must be an integer.", field="head")
    head = int(head)
    if head < 0 or head >= size:
        raise OutOfRangeError(f"Initial head position ({head}) must be between 0 and {size - 1}.", field="head")

    # 3. Direction
    if not isinstance(direction, str):
        raise InvalidInputError("Direction must be a string ('left' or 'right').", field="direction")
    direction_clean = direction.strip().lower()
    if direction_clean not in ("left", "right"):
        raise InvalidInputError("Direction must be either 'left' or 'right'.", field="direction")

    # 4. Milliseconds per cylinder
    if not isinstance(ms_per_cyl, (int, float)) or isinstance(ms_per_cyl, bool):
        try:
            ms_per_cyl = float(ms_per_cyl)
        except (ValueError, TypeError):
            raise InvalidInputError("ms_per_cyl must be a positive numeric value.", field="ms_per_cyl")
    ms_per_cyl = float(ms_per_cyl)
    if ms_per_cyl <= 0.0 or ms_per_cyl > 1000.0:
        raise OutOfRangeError("ms_per_cyl must be greater than 0 and at most 1000 ms.", field="ms_per_cyl")

    # 5. Request Queue
    if requests is None:
        raise EmptyInputError("Request queue cannot be null.", field="requests")

    if isinstance(requests, str):
        parts = [p.strip() for p in requests.replace(" ", ",").split(",") if p.strip()]
        cleaned_reqs: List[int] = []
        for p in parts:
            try:
                cleaned_reqs.append(int(p))
            except ValueError:
                raise InvalidInputError(f"Invalid cylinder value in queue: '{p}'. Must be integer.", field="requests")
        requests = cleaned_reqs

    if not isinstance(requests, list):
        raise InvalidInputError("Requests must be a list of integers.", field="requests")

    if len(requests) == 0:
        raise EmptyInputError("Request queue cannot be empty.", field="requests")

    if len(requests) > 500:
        raise OutOfRangeError("Request queue length cannot exceed 500 cylinders.", field="requests")

    sanitized_requests: List[int] = []
    for idx, r in enumerate(requests):
        if not isinstance(r, (int, float)) or isinstance(r, bool):
            try:
                r = int(r)
            except (ValueError, TypeError):
                raise InvalidInputError(f"Request at index {idx} ('{r}') must be an integer.", field="requests")
        r_int = int(r)
        if r_int < 0 or r_int >= size:
            raise OutOfRangeError(
                f"Request cylinder {r_int} at index {idx} is out of bounds (disk size: 0..{size - 1}).",
                field="requests"
            )
        sanitized_requests.append(r_int)

    # 6. Algorithm (if specified)
    if algorithm is not None and allowed_algorithms:
        if algorithm not in allowed_algorithms:
            raise InvalidInputError(
                f"Unknown algorithm '{algorithm}'. Must be one of: {', '.join(allowed_algorithms)}.",
                field="algorithm"
            )

    return sanitized_requests, head, size, direction_clean, ms_per_cyl
