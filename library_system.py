'''
Template
Lakshay 
May 24th 2024
ICS4U0
Mr.Manyanga
Overview:
    This program is a command-line based Library Management System that allows users to perform various actions 
    based on their roles (Admin, User, Guest). The system supports basic library operations such as displaying 
    available books, borrowing and returning books, and managing the library's inventory. It uses a MySQL database
    to store and manage data about books, users, and borrowing records.
'''


import datetime
import mysql.connector
from hashlib import sha256
import sys

class Library:
    def __init__(self, user_role):
        # Initialize database connection and set library attributes
        self.conn = mysql.connector.connect(
            host="localhost",
            user="Admin1",
            password="AdminPassword",
            database="library_system"
        )
        self.cursor = self.conn.cursor()
        self.library_name = "Lakshay's Library"
        self.user_role = user_role
        self.current_user = None

    def display_books(self):
        # Display a list of books in the library, including availability and who borrowed them
        try:
            self.cursor.execute('''
                SELECT books.id, books.title, books.author, books.availability, users.username 
                FROM books 
                LEFT JOIN borrowed_books ON books.id = borrowed_books.book_id AND borrowed_books.return_date IS NULL
                LEFT JOIN users ON borrowed_books.user_id = users.id
            ''')
            books = self.cursor.fetchall()
            print("-" * 20, "List of Books", "-" * 20)
            print("{:<10} {:<30} {:<20} {:<15} {:<20}".format("Books ID", "Title", "Author", "Availability", "Borrowed By"))
            print("-" * 100)
            for book in books:
                availability = "Available" if book[3] else "Not Available"
                borrowed_by = book[4] if book[4] else "N/A"
                if self.user_role != 'Admin':
                    borrowed_by = "N/A"
                print("{:<10} {:<30} {:<20} {:<15} {:<20}".format(book[0], book[1], book[2], availability, borrowed_by))
        except mysql.connector.Error as err:
            print(f"Database Error: {err}")

    def borrow_books(self):
        # Borrow a book from the library
        self.display_books()
        book_id = input("Enter book ID to borrow: ")
        if not self.book_exists(book_id):
            print("Invalid book ID.")
            return
        username = self.current_user
        try:
            self.cursor.execute('SELECT availability FROM books WHERE id = %s', (book_id,))
            availability = self.cursor.fetchone()[0]
            if availability:
                self.cursor.execute('UPDATE books SET availability = FALSE WHERE id = %s', (book_id,))
                self.cursor.execute('''
                    INSERT INTO borrowed_books (user_id, book_id, borrow_date) 
                    VALUES ((SELECT id FROM users WHERE username = %s), %s, %s)
                ''', (username, book_id, datetime.datetime.now().strftime("%Y-%m-%d")))
                self.conn.commit()
                print("Book borrowed successfully.")
            else:
                print("Book is not available.")
        except mysql.connector.Error as err:
            print(f"Database Error: {err}")

    def add_books(self):
        # Add a new book to the library
        new_book = input("Enter the title of the Book: ")
        new_author = input("Enter the author of the Book: ")
        if not new_book:
            print("Book title cannot be empty.")
            return
        try:
            self.cursor.execute('INSERT INTO books (title, author, availability) VALUES (%s, %s, TRUE)', (new_book, new_author))
            self.conn.commit()
            print(f"'{new_book}' by {new_author} has successfully been added to the database.")
        except mysql.connector.Error as err:
            print(f"Database Error: {err}")

    def remove_books(self):
        # Remove a book from the library
        self.display_books()
        book_id = input("Enter the book ID to remove: ")
        if not self.book_exists(book_id):
            print("Invalid book ID.")
            return
        try:
            # Check if the book is currently borrowed
            self.cursor.execute('SELECT * FROM borrowed_books WHERE book_id = %s AND return_date IS NULL', (book_id,))
            if self.cursor.fetchone():
                print("Cannot remove a book that is currently borrowed.")
                return
            self.cursor.execute('DELETE FROM books WHERE id = %s', (book_id,))
            self.conn.commit()
            print("Book removed successfully.")
        except mysql.connector.Error as err:
            print(f"Database Error: {err}")

    def display_borrowed_books(self):
        # Display books borrowed by the current user
        try:
            self.cursor.execute('''
                SELECT books.id, books.title, books.author, borrowed_books.borrow_date 
                FROM books 
                JOIN borrowed_books ON books.id = borrowed_books.book_id 
                JOIN users ON borrowed_books.user_id = users.id 
                WHERE users.username = %s AND borrowed_books.return_date IS NULL
            ''', (self.current_user,))
            books = self.cursor.fetchall()
            if not books:
                print("You have not borrowed any books.")
                return
            print("-" * 20, "Borrowed Books", "-" * 20)
            print("{:<10} {:<30} {:<20} {:<15}".format("Books ID", "Title", "Author", "Borrow Date"))
            print("-" * 80)
            for book in books:
                print("{:<10} {:<30} {:<20} {:<15}".format(book[0], book[1], book[2], book[3]))
        except mysql.connector.Error as err:
            print(f"Database Error: {err}")

    def return_books(self):
        # Return a book to the library
        self.display_borrowed_books()
        book_id = input("Enter the book ID to return: ")
        if not self.book_exists(book_id):
            print("Invalid book ID.")
            return
        try:
            self.cursor.execute('''
                SELECT * FROM borrowed_books 
                WHERE book_id = %s AND user_id = (SELECT id FROM users WHERE username = %s) AND return_date IS NULL
            ''', (book_id, self.current_user))
            if not self.cursor.fetchone():
                print("You do not hold this book.")
                return
            return_date = datetime.datetime.now().strftime("%Y-%m-%d")
            self.cursor.execute('UPDATE books SET availability = TRUE WHERE id = %s', (book_id,))
            self.cursor.execute('''
                UPDATE borrowed_books 
                SET return_date = %s 
                WHERE book_id = %s AND user_id = (SELECT id FROM users WHERE username = %s)
            ''', (return_date, book_id, self.current_user))
            self.conn.commit()
            print("Book returned successfully.")
        except mysql.connector.Error as err:
            print(f"Database Error: {err}")

    def book_exists(self, book_id):
        # Check if a book exists in the library
        try:
            self.cursor.execute('SELECT * FROM books WHERE id = %s', (book_id,))
            return bool(self.cursor.fetchone())
        except mysql.connector.Error as err:
            print(f"Database Error: {err}")
            return False

    def authenticate_user(self, username, password):
        # Authenticate user credentials
        password_hash = sha256(password.encode()).hexdigest()
        try:
            self.cursor.execute('SELECT * FROM users WHERE username = %s AND password_hash = %s', (username, password_hash))
            return bool(self.cursor.fetchone())
        except mysql.connector.Error as err:
            print(f"Database Error: {err}")
            return False
    
    def add_user(self):
        # Add a new user to the system
        username = input("Enter a new username: ")
        password = input("Enter a new password: ")
        password_hash = sha256(password.encode()).hexdigest()
        role = 'User'
        try:
            self.cursor.execute('INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)', (username, password_hash, role))
            self.conn.commit()
            print("User created successfully.")
            self.conn.close()  # Close the connection
            # Reopen the connection
            self.conn = mysql.connector.connect(
                host="localhost",
                user="Admin1",
                password="AdminPassword",
                database="library_system"
            )
            self.cursor = self.conn.cursor()
        except mysql.connector.Error as err:
            print(f"Database Error: {err}")

    def check_role(self):
        # Return the role of the current user
        return self.user_role

def initial_prompt():
    # Initial prompt for user to log in, sign up, or continue as a guest
    while True:
        print("1. Login")
        print("2. Sign Up")
        print("3. Continue as Guest")
        choice = input("Choose an option: ")
        if choice == "1":
            return login()
        elif choice == "2":
            Library('Admin').add_user()
        elif choice == "3":
            return "Guest", None
        else:
            print("Invalid choice. Please try again.")

def login():
    # Handle user login
    conn = mysql.connector.connect(
        host="localhost",
        user="Admin1",
        password="AdminPassword",
        database="library_system"
    )
    cursor = conn.cursor()
    while True:
        username = input("Enter your username: ")
        password = input("Enter your password: ")
        password_hash = sha256(password.encode()).hexdigest()
        cursor.execute('SELECT role FROM users WHERE username = %s AND password_hash = %s', (username, password_hash))
        result = cursor.fetchone()
        if result:
            return result[0], username
        else:
            print("Login failed. Please try again, create a new account, or continue as a guest.")
            while True: 
                print("1. Try Again")
                print("2. Create New Account")
                print("3. Continue as Guest")
                option = input("Choose an option: ")
                if option == "1":
                    break
                elif option == "2":
                    Library('Admin').add_user()
                    break
                elif option == "3":
                    return "Guest", None
                else: 
                    print("Invalid choice. Please try again.")

def main_menu(library):
    # Main menu for user interactions
    while True:
        print("\nChoose an option:")
        print("1. Display Books")
        if library.user_role in ['Admin', 'User']:
            print("2. Borrow Book")
            print("3. Return Book")
        if library.user_role == 'Admin':
            print("4. Add Book")
            print("5. Remove Book")
        if library.user_role == 'User':
            print("6. My Borrowed Books")
        if library.user_role == "Guest":
            print("7. Back to login page")
        if library.user_role in ['Admin', 'User']:
            print("8. Logout")
        print("0. Quit")
        
        choice = input("Enter your choice: ").strip()
        if choice == "1":
            library.display_books()
        elif choice == "2" and library.user_role in ['Admin', 'User']:
            library.borrow_books()
        elif choice == "3" and library.user_role in ['Admin', 'User']:
            library.return_books()
        elif choice == "4" and library.user_role == 'Admin':
            library.add_books()
        elif choice == "5" and library.user_role == 'Admin':
            library.remove_books()
        elif choice == "6" and library.user_role == 'User':
            library.display_borrowed_books()
        elif choice == "7" and library.user_role == "Guest": 
            main()
        elif choice == "8" and library.user_role in ['Admin', 'User']:
            user_role, username = initial_prompt()
            library.user_role = user_role
            library.current_user = username
        elif choice == "0":
            print("Exiting library... goodbye!")
            sys.exit()
        else:
            print("Invalid choice.")

def main():
    
    user_role, username = initial_prompt()
    library = Library(user_role)
    library.current_user = username
    print(f"{'-' * 20} Welcome to {library.library_name} {'-' * 20}")
    main_menu(library)

print("Welcome to the Library System")
if __name__ == "__main__":
    main()
