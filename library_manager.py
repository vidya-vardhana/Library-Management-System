"""Library Management System - core logic.

Manages books and members, and handles issuing / returning
books with due dates and late fines. Data is stored in JSON.
"""
import json
import os
from datetime import date, timedelta

LOAN_DAYS = 14
FINE_PER_DAY = 2  # rupees per day late
MAX_BOOKS_PER_MEMBER = 3


class LibraryError(Exception):
    pass


class LibraryManager:
    def __init__(self, data_file="library.json"):
        self.data_file = data_file
        data = self._load()
        self.books = data.get("books", {})
        self.members = data.get("members", {})
        self.loans = data.get("loans", [])

    # ---------- persistence ----------
    def _load(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save(self):
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump({"books": self.books, "members": self.members,
                       "loans": self.loans}, f, indent=2)

    # ---------- books ----------
    def add_book(self, book_id, title, author, copies=1):
        book_id = book_id.strip().upper()
        if not book_id or not title.strip():
            raise ValueError("Book ID and title are required")
        if book_id in self.books:
            raise LibraryError(f"Book {book_id} already exists")
        copies = int(copies)
        if copies < 1:
            raise ValueError("Copies must be at least 1")
        self.books[book_id] = {"book_id": book_id, "title": title.strip(),
                               "author": author.strip(), "total": copies,
                               "available": copies}
        self._save()
        return self.books[book_id]

    def get_book(self, book_id):
        book_id = book_id.strip().upper()
        if book_id not in self.books:
            raise LibraryError(f"Book {book_id} not found")
        return self.books[book_id]

    def list_books(self):
        return sorted(self.books.values(), key=lambda b: b["book_id"])

    def search_books(self, text):
        text = text.lower()
        return [b for b in self.list_books()
                if text in b["title"].lower() or text in b["author"].lower()
                or text in b["book_id"].lower()]

    def update_book(self, book_id, title="", author="", copies=""):
        book = self.get_book(book_id)
        if title.strip():
            book["title"] = title.strip()
        if author.strip():
            book["author"] = author.strip()
        if str(copies).strip():
            copies = int(copies)
            on_loan = book["total"] - book["available"]
            if copies < on_loan:
                raise LibraryError(f"{on_loan} copies are on loan; total cannot be {copies}")
            book["available"] = copies - on_loan
            book["total"] = copies
        self._save()
        return book

    def delete_book(self, book_id):
        book = self.get_book(book_id)
        if book["available"] != book["total"]:
            raise LibraryError("Cannot delete a book that has copies on loan")
        del self.books[book["book_id"]]
        self._save()
        return book

    # ---------- members ----------
    def add_member(self, member_id, name, phone=""):
        member_id = member_id.strip().upper()
        if not member_id or not name.strip():
            raise ValueError("Member ID and name are required")
        if member_id in self.members:
            raise LibraryError(f"Member {member_id} already exists")
        self.members[member_id] = {"member_id": member_id, "name": name.strip(),
                                   "phone": phone.strip()}
        self._save()
        return self.members[member_id]

    def get_member(self, member_id):
        member_id = member_id.strip().upper()
        if member_id not in self.members:
            raise LibraryError(f"Member {member_id} not found")
        return self.members[member_id]

    def list_members(self):
        return sorted(self.members.values(), key=lambda m: m["member_id"])

    # ---------- loans ----------
    def active_loans(self, member_id=None):
        return [ln for ln in self.loans if ln["returned_on"] is None
                and (member_id is None or ln["member_id"] == member_id.strip().upper())]

    def issue_book(self, book_id, member_id, today=None):
        today = today or date.today()
        book = self.get_book(book_id)
        member = self.get_member(member_id)
        if book["available"] < 1:
            raise LibraryError(f"No copies of {book['book_id']} available")
        held = self.active_loans(member["member_id"])
        if len(held) >= MAX_BOOKS_PER_MEMBER:
            raise LibraryError(f"Member already holds {MAX_BOOKS_PER_MEMBER} books")
        if any(ln["book_id"] == book["book_id"] for ln in held):
            raise LibraryError("Member already has a copy of this book")
        loan = {"book_id": book["book_id"], "member_id": member["member_id"],
                "issued_on": today.isoformat(),
                "due_on": (today + timedelta(days=LOAN_DAYS)).isoformat(),
                "returned_on": None, "fine": 0}
        book["available"] -= 1
        self.loans.append(loan)
        self._save()
        return loan

    def return_book(self, book_id, member_id, today=None):
        today = today or date.today()
        book_id, member_id = book_id.strip().upper(), member_id.strip().upper()
        for loan in self.active_loans(member_id):
            if loan["book_id"] == book_id:
                late_days = (today - date.fromisoformat(loan["due_on"])).days
                loan["fine"] = max(0, late_days) * FINE_PER_DAY
                loan["returned_on"] = today.isoformat()
                self.books[book_id]["available"] += 1
                self._save()
                return loan
        raise LibraryError(f"No active loan of {book_id} for member {member_id}")
