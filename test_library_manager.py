import os
import tempfile
import unittest
from datetime import date, timedelta

from library_manager import LibraryManager, LibraryError, MAX_BOOKS_PER_MEMBER


class TestLibraryManager(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        os.remove(self.path)
        self.lib = LibraryManager(self.path)
        self.lib.add_book("b1", "Clean Code", "Robert Martin", 2)
        self.lib.add_member("m1", "Ravi")

    def tearDown(self):
        if os.path.exists(self.path):
            os.remove(self.path)

    def test_add_and_search_book(self):
        self.assertEqual(self.lib.get_book("B1")["title"], "Clean Code")
        self.assertEqual(len(self.lib.search_books("martin")), 1)
        with self.assertRaises(LibraryError):
            self.lib.add_book("B1", "Dup", "X")

    def test_issue_and_return_on_time(self):
        today = date(2026, 12, 1)
        self.lib.issue_book("B1", "M1", today)
        self.assertEqual(self.lib.get_book("B1")["available"], 1)
        loan = self.lib.return_book("B1", "M1", today + timedelta(days=10))
        self.assertEqual(loan["fine"], 0)
        self.assertEqual(self.lib.get_book("B1")["available"], 2)

    def test_late_fine(self):
        today = date(2026, 12, 1)
        self.lib.issue_book("B1", "M1", today)
        loan = self.lib.return_book("B1", "M1", today + timedelta(days=17))
        self.assertEqual(loan["fine"], 6)  # 3 days late x Rs 2

    def test_no_copies_left(self):
        self.lib.add_member("M2", "Sita")
        self.lib.add_member("M3", "Anu")
        self.lib.issue_book("B1", "M1")
        self.lib.issue_book("B1", "M2")
        with self.assertRaises(LibraryError):
            self.lib.issue_book("B1", "M3")

    def test_member_limit(self):
        for i in range(MAX_BOOKS_PER_MEMBER + 1):
            self.lib.add_book(f"X{i}", f"Book {i}", "A")
        for i in range(MAX_BOOKS_PER_MEMBER):
            self.lib.issue_book(f"X{i}", "M1")
        with self.assertRaises(LibraryError):
            self.lib.issue_book(f"X{MAX_BOOKS_PER_MEMBER}", "M1")

    def test_cannot_delete_book_on_loan(self):
        self.lib.issue_book("B1", "M1")
        with self.assertRaises(LibraryError):
            self.lib.delete_book("B1")

    def test_update_copies(self):
        self.lib.issue_book("B1", "M1")
        self.lib.update_book("B1", copies="5")
        self.assertEqual(self.lib.get_book("B1")["available"], 4)
        with self.assertRaises(LibraryError):
            self.lib.update_book("B1", copies="0")

    def test_persistence(self):
        self.lib.issue_book("B1", "M1")
        reloaded = LibraryManager(self.path)
        self.assertEqual(len(reloaded.active_loans("M1")), 1)


if __name__ == "__main__":
    unittest.main()
