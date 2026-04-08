import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import json
import os
import datetime

# --- Configuration & Global Variables ---
FILE_NAME = 'library_data.json'
next_id = 1 

# --- File Handling Functions (Standard Logic) ---

def load_data():
    """Loads the book records and updates the next ID from the JSON file."""
    global next_id
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, 'r') as file:
                data = json.load(file)
                library = data.get('books', [])
                
                if library:
                    max_id = max(book['id'] for book in library)
                    next_id = max_id + 1
                
                for book in library:
                    if 'history' not in book:
                        book['history'] = []
                
                return library
        except json.JSONDecodeError:
            return []
        except Exception:
            return []
    else:
        return []

def save_data(library):
    """Saves the current list of book records to the JSON file."""
    try:
        data = {'books': library, 'next_id': next_id}
        with open(FILE_NAME, 'w') as file:
            json.dump(data, file, indent=4)
    except Exception:
        pass

def find_book(library, book_id):
    """Searches the library by Book ID and returns the book dictionary or None."""
    try:
        book_id = int(book_id)
    except ValueError:
        return None
        
    for book in library:
        if book['id'] == book_id:
            return book
    return None

# --- Tkinter Helper Functions (Standard Logic) ---

def setup_book_list_display(root):
    """Creates and configures the Treeview widget for displaying books."""
    
    columns = ('ID', 'Title', 'Author', 'Status', 'Borrower', 'Time Added')
    tree = ttk.Treeview(root, columns=columns, show='headings')
    
    tree.heading('ID', text='ID', anchor=tk.CENTER)
    tree.heading('Title', text='Title', anchor=tk.W)
    tree.heading('Author', text='Author', anchor=tk.W)
    tree.heading('Status', text='Status', anchor=tk.CENTER)
    tree.heading('Borrower', text='Borrower', anchor=tk.W)
    tree.heading('Time Added', text='Time Added', anchor=tk.CENTER)
    
    tree.column('ID', width=30, anchor=tk.CENTER)
    tree.column('Title', width=180, anchor=tk.W)
    tree.column('Author', width=120, anchor=tk.W)
    tree.column('Status', width=70, anchor=tk.CENTER)
    tree.column('Borrower', width=100, anchor=tk.W)
    tree.column('Time Added', width=120, anchor=tk.CENTER)
    
    return tree

def refresh_book_display(library_list, tree):
    """Clears and re-populates the Treeview with current library data."""
    for item in tree.get_children():
        tree.delete(item)
    
    for book in library_list:
        status_text = "Available"
        if not book['available']:
            time_str = book.get('time_borrowed', 'N/A')
            status_text = f"BORROWED ({time_str})"
            
        tree.insert('', tk.END, iid=book['id'], values=(
            book['id'],
            book['title'],
            book['author'],
            status_text,
            book.get('borrower_name', 'N/A'),
            book.get('time_added', 'N/A')
        ))

LMS_LIBRARY = load_data()


# --- Main Application Class (UI Structure with Final Styling) ---

class LibraryApp:
    def __init__(self, master):
        self.master = master
        master.title("Library Management System (Professional)")
        master.geometry("1150x650") 
        master.resizable(False, False)
        
        global LMS_LIBRARY
        self.library = LMS_LIBRARY
        
        # --- Professional Styling ---
        self.style = ttk.Style()
        self.style.theme_use('clam') 
        
        # Define Color Palette
        PRIMARY_COLOR = '#004085'  # Dark Navy Blue
        ACCENT_COLOR = '#cce5ff'   # Light Blue
        SUCCESS_COLOR = '#155724'  # Dark Green
        DANGER_COLOR = '#721c24'   # Dark Red
        
        # Configure general styles
        self.style.configure('.', background='#ffffff', foreground='#333333', font=('Arial', 9))
        self.style.configure('TFrame', background='#ffffff')
        self.style.configure('TLabel', background='#ffffff', foreground='#333333')
        self.style.configure('TNotebook.Tab', padding=[10, 5], font=('Arial', 10, 'bold'))
        
        # Custom button styles for clarity and professionalism
        self.style.configure('Add.TButton', background=ACCENT_COLOR, foreground=SUCCESS_COLOR, borderwidth=1, font=('Arial', 9, 'bold'))
        self.style.configure('Delete.TButton', background=ACCENT_COLOR, foreground=DANGER_COLOR, borderwidth=1, font=('Arial', 9, 'bold'))
        self.style.configure('Action.TButton', background=ACCENT_COLOR, foreground=PRIMARY_COLOR, borderwidth=1, font=('Arial', 9, 'bold'))
        self.style.configure('Primary.TButton', background=PRIMARY_COLOR, foreground='#ffffff', font=('Arial', 9, 'bold'))
        # -----------------------------

        # --- Layout Frames ---
        self.control_frame = ttk.Frame(master, padding="10 10 10 0", style='TFrame')
        self.control_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        self.display_frame = ttk.Frame(master, padding="10", style='TFrame')
        self.display_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.create_control_tabs()
        
        self.book_tree = setup_book_list_display(self.display_frame)
        self.book_tree.pack(fill=tk.BOTH, expand=True)
        
        # --- FIX: Bind selection event to Treeview ---
        # This allows the click event to populate the ID field, enabling 'View Details'
        self.book_tree.bind('<<TreeviewSelect>>', self.on_book_select)
        # --------------------------------------------
        
        ttk.Button(self.display_frame, text="View Details / History", command=self.view_details_ui, 
                   width=30, style='Action.TButton').pack(pady=(5, 10))
        
        refresh_book_display(self.library, self.book_tree)
        master.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_control_tabs(self):
        """Creates the tabbed interface for controls."""
        self.notebook = ttk.Notebook(self.control_frame)
        self.notebook.pack(pady=10, fill='both', expand=True)

        self.tab_management = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_management, text="📚 Management")
        self.create_management_widgets(self.tab_management)
        
        self.tab_utility = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_utility, text="🔍 Utilities")
        self.create_utility_widgets(self.tab_utility)


    def create_management_widgets(self, parent):
        """Widgets for Add, Update, Borrow, Return, Delete using grid layout."""
        
        ttk.Label(parent, text="📖 Book Operations", font=('Arial', 12, 'bold')).pack(pady=10)
        
        input_frame = ttk.Frame(parent)
        input_frame.pack(fill='x', pady=5)
        
        INPUT_WIDTH = 35
        
        fields = ["Title:", "Author:", "ISBN:", "Borrower Name:"]
        self.entry_vars = {} 

        for i, field in enumerate(fields):
            ttk.Label(input_frame, text=field, anchor='w').grid(row=i, column=0, padx=5, pady=5, sticky='w')
            entry = ttk.Entry(input_frame, width=INPUT_WIDTH)
            entry.grid(row=i, column=1, padx=5, pady=5, sticky='e')
            self.entry_vars[field.replace(':', '').replace(' ', '_').lower()] = entry
        
        self.title_entry = self.entry_vars['title']
        self.author_entry = self.entry_vars['author']
        self.isbn_entry = self.entry_vars['isbn']
        self.borrower_entry = self.entry_vars['borrower_name']

        # Label indicating that the ID is auto-populated
        ttk.Label(parent, text="Book ID for Action: (Auto-filled by selection)", font=('Arial', 9, 'italic')).pack(pady=(10, 0))
        self.id_entry = ttk.Entry(parent, width=INPUT_WIDTH)
        self.id_entry.pack(pady=(0, 10))

        # Action Buttons
        ttk.Button(parent, text="➕ Add New Book", command=self.add_book_ui, width=INPUT_WIDTH, style='Add.TButton').pack(pady=3)
        ttk.Button(parent, text="🔄 Update Details", command=self.update_book_ui, width=INPUT_WIDTH, style='Action.TButton').pack(pady=3)
        ttk.Button(parent, text="🗑️ Delete Book", command=self.delete_book_ui, width=INPUT_WIDTH, style='Delete.TButton').pack(pady=3)
        ttk.Button(parent, text="➡️ Borrow Book", command=self.borrow_book_ui, width=INPUT_WIDTH, style='Action.TButton').pack(pady=3)
        ttk.Button(parent, text="⬅️ Return Book", command=self.return_book_ui, width=INPUT_WIDTH, style='Action.TButton').pack(pady=3)
        
    def create_utility_widgets(self, parent):
        """Widgets for Search and Sort in a separate tab."""
        
        INPUT_WIDTH = 35
        
        ttk.Label(parent, text="🔍 Search Books", font=('Arial', 12, 'bold')).pack(pady=(10, 5))
        
        ttk.Label(parent, text="Search Term (Title, Author, ID, Borrower):").pack(pady=(5, 0))
        self.search_entry = ttk.Entry(parent, width=INPUT_WIDTH)
        self.search_entry.pack(pady=5)
        
        search_frame = ttk.Frame(parent)
        search_frame.pack(pady=10)
        
        ttk.Button(search_frame, text="🔍 Search", command=self.search_books_ui, width=15).pack(side=tk.LEFT, padx=2)
        ttk.Button(search_frame, text="Show All", command=self.clear_search_ui, width=15).pack(side=tk.LEFT, padx=2)
        
        # --- Separator ---
        ttk.Separator(parent, orient='horizontal').pack(fill='x', pady=20)
        
        # --- Sorting Feature ---
        ttk.Label(parent, text="↕️ Sort Books", font=('Arial', 12, 'bold')).pack(pady=(0, 5))
        
        ttk.Label(parent, text="Sort By:").pack(pady=(5, 0))
        sort_options = ['ID', 'Title', 'Author', 'Status', 'Time Added'] 
        self.sort_var = tk.StringVar(parent)
        self.sort_var.set(sort_options[0])
        
        self.sort_dropdown = ttk.Combobox(parent, textvariable=self.sort_var, values=sort_options, state="readonly", width=INPUT_WIDTH - 2)
        self.sort_dropdown.pack(pady=5)
        
        ttk.Button(parent, text="↕️ Apply Sort", command=self.sort_books_ui, width=INPUT_WIDTH, style='Action.TButton').pack(pady=5)

    # --- FIX: New method to handle Treeview selection ---
    def on_book_select(self, event):
        """Copies the selected book's ID to the ID entry field."""
        selected_item = self.book_tree.selection()
        if selected_item:
            book_id = self.book_tree.item(selected_item)['iid']
            
            # Clear and insert the ID into the action field
            self.id_entry.delete(0, tk.END)
            self.id_entry.insert(0, book_id)
    # ----------------------------------------------------

    # --- Feature Implementation Methods (Logic remains the same) ---
    def add_book_ui(self):
        global next_id
        
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        isbn = self.isbn_entry.get().strip()

        if not title or not author:
            messagebox.showerror("Input Error", "Title and Author are required.")
            return

        current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        
        new_book = {
            'id': next_id,
            'title': title,
            'author': author,
            'isbn': isbn if isbn else 'N/A',
            'available': True,
            'time_added': current_time, 
            'time_borrowed': '',
            'time_returned': '',
            'borrower_name': '',
            'history': []
        }
        
        self.library.append(new_book)
        next_id += 1
        save_data(self.library)
        
        refresh_book_display(self.library, self.book_tree)
        for entry in self.entry_vars.values():
            entry.delete(0, tk.END)
            
        messagebox.showinfo("Success", f"Book '{title}' (ID: {new_book['id']}) added successfully!")

    def update_book_ui(self):
        book_id_input = self.id_entry.get().strip()
        book = find_book(self.library, book_id_input)

        if book:
            new_title = self.title_entry.get().strip()
            new_author = self.author_entry.get().strip()
            new_isbn = self.isbn_entry.get().strip()
            
            if not new_title and not new_author and not new_isbn:
                messagebox.showwarning("Warning", "Enter new details in the input fields.")
                return

            if new_title: book['title'] = new_title
            if new_author: book['author'] = new_author
            if new_isbn: book['isbn'] = new_isbn
            
            save_data(self.library)
            refresh_book_display(self.library, self.book_tree)
            self.id_entry.delete(0, tk.END)
            for entry in self.entry_vars.values(): entry.delete(0, tk.END)
            messagebox.showinfo("Success", f"Book ID {book['id']} details updated successfully.")
        else:
            messagebox.showerror("Error", f"Book with ID '{book_id_input}' not found.")

    def delete_book_ui(self):
        book_id_input = self.id_entry.get().strip()
        book_to_delete = find_book(self.library, book_id_input)

        if not book_to_delete:
            messagebox.showerror("Error", f"Book ID {book_id_input} not found.")
            return

        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{book_to_delete['title']}' (ID: {book_to_delete['id']})?"):
            self.library.remove(book_to_delete)
            save_data(self.library)
            refresh_book_display(self.library, self.book_tree)
            self.id_entry.delete(0, tk.END)
            messagebox.showinfo("Success", "Book deleted successfully.")

    def borrow_book_ui(self):
        book_id_input = self.id_entry.get().strip()
        borrower = self.borrower_entry.get().strip()
        book = find_book(self.library, book_id_input)
        
        if not borrower:
            messagebox.showwarning("Input Required", "Please enter the Borrower Name.")
            return

        if book and book['available']:
            current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
            book['available'] = False
            book['time_borrowed'] = current_time
            book['borrower_name'] = borrower
            book['time_returned'] = '' 
            
            book['history'].append({
                'action': 'BORROWED',
                'name': borrower,
                'time': current_time
            })
            
            save_data(self.library)
            refresh_book_display(self.library, self.book_tree)
            self.id_entry.delete(0, tk.END)
            self.borrower_entry.delete(0, tk.END)
            messagebox.showinfo("Success", f"Book '{book['title']}' borrowed by {borrower}.")
            
        elif book and not book['available']:
            messagebox.showwarning("Status", f"Book '{book['title']}' is already borrowed by {book.get('borrower_name', 'an unknown person')}.")
        else:
            messagebox.showerror("Error", f"Book ID {book_id_input} not found.")

    def return_book_ui(self):
        book_id_input = self.id_entry.get().strip()
        book = find_book(self.library, book_id_input)

        if book and not book['available']:
            current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
            last_borrower = book.get('borrower_name', 'Unknown')
            
            book['available'] = True
            book['time_returned'] = current_time
            book['time_borrowed'] = ''
            
            book['history'].append({
                'action': 'RETURNED',
                'name': last_borrower, 
                'time': current_time
            })
            
            book['borrower_name'] = 'N/A (Returned)' 
            
            save_data(self.library)
            refresh_book_display(self.library, self.book_tree)
            self.id_entry.delete(0, tk.END)
            self.borrower_entry.delete(0, tk.END)
            messagebox.showinfo("Success", f"Book '{book['title']}' returned successfully.")
        
        elif book and book['available']:
            messagebox.showwarning("Status", f"Book '{book['title']}' was not borrowed.")
        else:
            messagebox.showerror("Error", f"Book ID {book_id_input} not found.")

    def view_details_ui(self):
        selected_item = self.book_tree.selection()
        if not selected_item:
            messagebox.showwarning("Selection Error", "Please select a book from the list to view its history.")
            return
        
        # --- FIX STARTS HERE ---
        try:
            # FIX: Get the internal item identifier directly from the selection tuple (it's the first element)
            selected_item_id = selected_item[0]
            
            # Use the item method to retrieve the item's values (for robustness)
            item_data = self.book_tree.item(selected_item_id)
            
            # The book ID is the first value in the 'values' list (based on your column definition)
            book_id = int(item_data['values'][0]) 
            
        except IndexError:
            # This happens if the row was selected but data couldn't be retrieved
            messagebox.showerror("Error", "Could not retrieve book data.")
            return
        except ValueError:
            messagebox.showerror("Error", "Could not determine book ID.")
            return
        # --- FIX ENDS HERE ---
            
        book = find_book(self.library, book_id)

        if not book:
            messagebox.showerror("Error", f"Book ID {book_id} not found.")
            return
        
        # ... (rest of the history window creation code) ...
        details_window = tk.Toplevel(self.master)
        details_window.title(f"History for: {book['title']} (ID: {book_id})")
        details_window.geometry("600x400")
        details_window.resizable(False, False)
        
        ttk.Label(details_window, text=f"Borrowing History Log", font=('Arial', 14, 'bold')).pack(pady=10)

        history_tree = ttk.Treeview(details_window, columns=('Action', 'Name', 'Time'), show='headings')
        history_tree.heading('Action', text='Action')
        history_tree.heading('Name', text='Borrower/Returnee')
        history_tree.heading('Time', text='Timestamp')
        
        history_tree.column('Action', width=120, anchor=tk.CENTER)
        history_tree.column('Name', width=200, anchor=tk.W)
        history_tree.column('Time', width=200, anchor=tk.CENTER)
        history_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Always show initial ADDED event
        history_tree.insert('', tk.END, values=('ADDED', 'System', book['time_added']))
        
        if book['history']:
            for entry in book['history']:
                history_tree.insert('', tk.END, values=(
                    entry['action'],
                    entry['name'],
                    entry['time']
                ))

    def search_books_ui(self):
        search_term = self.search_entry.get().strip().lower()
        
        if not search_term:
            messagebox.showwarning("Search", "Please enter a search term.")
            return

        filtered_list = []
        for book in self.library:
            if (search_term in str(book['id']) or
                search_term in book['title'].lower() or
                search_term in book['author'].lower() or
                search_term in book['isbn'].lower() or
                search_term in book.get('borrower_name', '').lower()
            ):
                filtered_list.append(book)
        
        refresh_book_display(filtered_list, self.book_tree)
        
        if not filtered_list:
            messagebox.showinfo("Search Result", f"No books found matching '{search_term}'.")

    def clear_search_ui(self):
        self.search_entry.delete(0, tk.END)
        refresh_book_display(self.library, self.book_tree)
        messagebox.showinfo("Display", "Showing all books.")


    def sort_books_ui(self):
        sort_by = self.sort_var.get()
        
        if sort_by == 'ID':
            self.library.sort(key=lambda book: book['id'])
        elif sort_by == 'Title':
            self.library.sort(key=lambda book: book['title'].lower())
        elif sort_by == 'Author':
            self.library.sort(key=lambda book: book['author'].lower())
        elif sort_by == 'Status':
            self.library.sort(key=lambda book: book['available']) 
        elif sort_by == 'Time Added':
             self.library.sort(key=lambda book: book['time_added']) 

        refresh_book_display(self.library, self.book_tree)
        save_data(self.library)
        messagebox.showinfo("Sort", f"Books sorted by {sort_by}.")

    def on_closing(self):
        if messagebox.askyesno("Exit", "Do you want to save and exit the application?"):
            save_data(self.library)
            self.master.destroy()

# --- Main Tkinter Loop ---

if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()