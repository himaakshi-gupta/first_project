"""Console menu of the Library Management System.

Run with:   python src/main.py
First time: python src/main.py --create-admin
"""
import getpass
import sys

import auth
import books
import circulation
import fines
import members
import reports
import reservation


def ask(text):
    return input(text).strip()


def ask_int(text):
    while True:
        try:
            return int(ask(text))
        except ValueError:
            print("Please enter a number.")


def show(rows):
    """Print a list of dictionaries as a simple table."""
    if not rows:
        print("  (no records)")
        return
    keys = list(rows[0].keys())
    print("  " + " | ".join(keys))
    for r in rows:
        print("  " + " | ".join(str(r[k]) for k in keys))


def safe(action):
    """Run a menu action and show friendly errors instead of crashing."""
    try:
        action()
    except ValueError as err:
        print("  Error:", err)
    except Exception as err:  # database errors, duplicate keys and so on
        print("  Database error:", err)


# ---------- actions ----------
def a_add_book():
    show(books.list_categories())
    isbn = ask("ISBN (13 digits): ")
    title = ask("Title: ")
    copies = ask_int("Number of copies: ")
    cat = ask_int("Category id: ")
    names = ask("Author names separated by commas: ")
    ids = [books.add_author(n.strip()) for n in names.split(",") if n.strip()]
    print("  Book added with id", books.add_book(isbn, title, copies, cat, author_ids=ids))


def a_search_book():
    show(books.search_books(ask("Search (title, ISBN, author or category): ")))


def a_add_category():
    print("  Category added with id", books.add_category(ask("Category name: ")))


def a_delete_book():
    books.delete_book(ask_int("Book id: "))
    print("  Book deleted.")


def a_register_member():
    print("  Member registered with id", members.register_member(
        ask("Full name: "), ask("Email: "), ask("Type (Student/Faculty/Public): ").title(), ask("Phone: ")))


def a_search_member():
    show(members.search_members(ask("Search (name, email or phone): ")))


def a_member_status():
    members.set_status(ask_int("Member id: "), ask("New status (Active/Suspended/Expired): ").title())
    print("  Status updated.")


def a_renew_member():
    members.renew_member(ask_int("Member id: "))
    print("  Membership renewed for one year.")


def a_issue(staff):
    issue_id, due = circulation.issue_book(ask_int("Member id: "), ask_int("Book id: "), staff["staff_id"])
    print(f"  Issued. Issue id {issue_id}. Due date {due}.")


def a_return():
    fine = circulation.return_book(ask_int("Issue id: "))
    print("  Book returned." + (f" Late fine: Rs. {fine}." if fine else " No fine."))


def a_history():
    show(circulation.member_history(ask_int("Member id: ")))


def a_pay_fine():
    member_id = ask_int("Member id: ")
    show(fines.list_unpaid(member_id))
    fines.pay_fine(ask_int("Fine id to mark as paid: "))
    print("  Fine marked as paid.")


def a_reserve():
    print("  Reservation id", reservation.reserve_book(ask_int("Member id: "), ask_int("Book id: ")))


def a_cancel_reservation():
    reservation.cancel_reservation(ask_int("Reservation id: "))
    print("  Reservation cancelled.")


def a_reports():
    circulation.mark_overdue()
    print("\n  Books currently issued:")
    show(reports.issued_books())
    print("\n  Overdue books:")
    show(reports.overdue_books())
    print("\n  Most borrowed books:")
    show(reports.most_borrowed())
    print(f"\n  Fines collected: Rs. {reports.fines_collected()}   Fines pending: Rs. {reports.fines_pending()}")


def a_add_staff():
    auth.create_staff(ask("Full name: "), ask("Email: "), ask("Role (Librarian/Administrator): ").title(),
                      ask("Username: "), getpass.getpass("Password: "))
    print("  Staff account created.")


# ---------- menus ----------
def menu(title, options):
    """Show a menu until the user chooses 0. options = [(label, function)]."""
    while True:
        print(f"\n=== {title} ===")
        for i, (label, _) in enumerate(options, 1):
            print(f"  {i}. {label}")
        print("  0. Back")
        choice = ask_int("Choose: ")
        if choice == 0:
            return
        if 1 <= choice <= len(options):
            safe(options[choice - 1][1])
        else:
            print("  Invalid choice.")


def main_menu(staff):
    items = [
        ("Books", lambda: menu("Books", [("Add book", a_add_book), ("Search book", a_search_book),
                                          ("Add category", a_add_category), ("Delete book", a_delete_book)])),
        ("Members", lambda: menu("Members", [("Register member", a_register_member),
                                              ("Search member", a_search_member),
                                              ("Change status", a_member_status), ("Renew membership", a_renew_member)])),
        ("Issue and return", lambda: menu("Issue and return", [
            ("Issue book", lambda: a_issue(staff)), ("Return book", a_return),
            ("Member history", a_history), ("Pay fine", a_pay_fine)])),
        ("Reservations", lambda: menu("Reservations", [("Reserve book", a_reserve),
                                                       ("Cancel reservation", a_cancel_reservation)])),
        ("Reports", a_reports),
    ]
    if auth.is_admin(staff):
        items.append(("Add staff account", a_add_staff))
    menu(f"MAIN MENU ({staff['full_name']}, {staff['role']})", items)


def create_admin():
    auth.create_staff(ask("Full name: "), ask("Email: "), "Administrator", ask("Username: "),
                      getpass.getpass("Password: "))
    print("Administrator created. You can now log in.")


def main():
    if "--create-admin" in sys.argv:
        safe(create_admin)
        return
    print("LIBRARY MANAGEMENT SYSTEM")
    for _ in range(3):
        staff = auth.login(ask("Username: "), getpass.getpass("Password: "))
        if staff:
            main_menu(staff)
            return
        print("Wrong username or password.")
    print("Too many failed attempts.")


if __name__ == "__main__":
    main()
