import unittest

from json_patch_diff import create_patch


class DiffTests(unittest.TestCase):
    def test_nested_add_remove_replace(self):
        before = {"a": {"old": 1, "same": 2}, "remove": True}
        after = {"a": {"new": 3, "same": 4}, "add": False}
        self.assertEqual(create_patch(before, after), [
            {"op": "remove", "path": "/remove"},
            {"op": "remove", "path": "/a/old"},
            {"op": "replace", "path": "/a/same", "value": 4},
            {"op": "add", "path": "/a/new", "value": 3},
            {"op": "add", "path": "/add", "value": False},
        ])

    def test_json_pointer_escapes(self):
        self.assertEqual(create_patch({"a/b": 1, "m~n": 2}, {"a/b": 3, "m~n": 2}), [
            {"op": "replace", "path": "/a~1b", "value": 3}
        ])

    def test_array_replaced_as_whole(self):
        self.assertEqual(create_patch([1, 2], [1, 3]), [{"op": "replace", "path": "", "value": [1, 3]}])

    def test_root_scalar_replaced(self):
        self.assertEqual(create_patch("old", "new"), [{"op": "replace", "path": "", "value": "new"}])

    def test_bool_and_number_are_different(self):
        self.assertEqual(create_patch({"x": True}, {"x": 1}), [{"op": "replace", "path": "/x", "value": 1}])

    def test_nested_bool_and_number_are_different(self):
        self.assertEqual(create_patch([True], [1]), [{"op": "replace", "path": "", "value": [1]}])

    def test_int_and_equal_float_are_equal_json_numbers(self):
        self.assertEqual(create_patch({"x": 1}, {"x": 1.0}), [])

    def test_no_change_is_empty_patch(self):
        self.assertEqual(create_patch({"a": [1, {"b": False}]}, {"a": [1, {"b": False}]}), [])

    def test_deterministic_key_order(self):
        self.assertEqual(create_patch({}, {"z": 1, "a": 2}), [
            {"op": "add", "path": "/a", "value": 2},
            {"op": "add", "path": "/z", "value": 1},
        ])


if __name__ == "__main__":
    unittest.main()
