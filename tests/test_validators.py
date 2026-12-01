"""Unit Tests for Defensive Disk Scheduling Validators and Domain Exceptions."""

import unittest

from core.validators import (
    EmptyInputError,
    InvalidInputError,
    OutOfRangeError,
    validate_disk_input,
)


class TestValidators(unittest.TestCase):

    def test_disk_invalid_size(self):
        with self.assertRaises(OutOfRangeError):
            validate_disk_input([10], 5, 1)  # size < 2
        with self.assertRaises(InvalidInputError):
            validate_disk_input([10], 5, "invalid")

    def test_disk_head_out_of_range(self):
        with self.assertRaises(OutOfRangeError):
            validate_disk_input([10], 250, 200)
        with self.assertRaises(OutOfRangeError):
            validate_disk_input([10], -1, 200)

    def test_disk_empty_queue(self):
        with self.assertRaises(EmptyInputError):
            validate_disk_input([], 50, 200)
        with self.assertRaises(EmptyInputError):
            validate_disk_input(None, 50, 200)

    def test_disk_request_out_of_bounds(self):
        with self.assertRaises(OutOfRangeError):
            validate_disk_input([50, 250], 100, 200)
        with self.assertRaises(OutOfRangeError):
            validate_disk_input([-5, 50], 100, 200)

    def test_disk_invalid_direction(self):
        with self.assertRaises(InvalidInputError):
            validate_disk_input([10, 20], 50, 200, direction="up")

    def test_disk_invalid_ms_per_cyl(self):
        with self.assertRaises(OutOfRangeError):
            validate_disk_input([10, 20], 50, 200, ms_per_cyl=0)


if __name__ == "__main__":
    unittest.main()
