"""Library Management System - command-line interface."""
from library_manager import LibraryManager, LibraryError


def show_books(books):
    if not books:
        print("No books found.")
        return
    print(f"{'ID':<8} {'Title':<30} {'Author':<20} Avail/Total")
    print("-" * 72)
    for b in books:
        print(f"{b['book_id']:<8} {b['title'][:29]:<30} {b['author'][:19]:<20} "
              f"{b['available']}/{b['total']}")


def main():
    lib = LibraryManager()
    menu = """
===== Library Management System =====
1. Add Book            6. Add Member
2. View All Books      7. View Members
3. Search Books        8. Issue Book
4. Update Book         9. Return Book
5. Delete Book        10. View Active Loans
0. Exit
"""
    while True:
        print(menu)
        c = input("Enter choice: ").strip()
        try:
            if c == "1":
                b = lib.add_book(input("Book ID: "), input("Title: "),
                                 input("Author: "), input("Copies: ") or 1)
                print(f"Book {b['book_id']} added.")
            elif c == "2":
                show_books(lib.list_books())
            elif c == "3":
                show_books(lib.search_books(input("Title / author / ID contains: ")))
            elif c == "4":
                bid = input("Book ID: ")
                lib.get_book(bid)
                print("Leave blank to keep the current value.")
                lib.update_book(bid, input("New title: "), input("New author: "),
                                input("New total copies: "))
                print("Book updated.")
            elif c == "5":
                b = lib.delete_book(input("Book ID: "))
                print(f"Book {b['book_id']} deleted.")
            elif c == "6":
                m = lib.add_member(input("Member ID: "), input("Name: "), input("Phone: "))
                print(f"Member {m['member_id']} added.")
            elif c == "7":
                for m in lib.list_members():
                    print(f"{m['member_id']:<10} {m['name']:<25} {m['phone']}")
            elif c == "8":
                loan = lib.issue_book(input("Book ID: "), input("Member ID: "))
                print(f"Issued. Due on {loan['due_on']}.")
            elif c == "9":
                loan = lib.return_book(input("Book ID: "), input("Member ID: "))
                msg = f"Returned. Fine: Rs {loan['fine']}" if loan["fine"] else "Returned on time."
                print(msg)
            elif c == "10":
                for ln in lib.active_loans():
                    print(f"{ln['book_id']:<8} -> {ln['member_id']:<10} due {ln['due_on']}")
            elif c == "0":
                print("Goodbye!")
                break
            else:
                print("Invalid choice.")
        except (LibraryError, ValueError) as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
