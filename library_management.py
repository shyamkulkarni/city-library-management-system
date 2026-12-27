# i'm using dictionaries to store books and members because they give instant lookup by ID
# saw a similar approach on stackoverflow for a library system
# ref: https://stackoverflow.com/questions/42472228/simple-library-management-system-using-python

books = {}
members = {}
log = []
bk_id = 1
mem_id = 1

def add_book(title, author, genre):
    global bk_id
    id = "BK" + str(bk_id).zfill(3)
    bk_id += 1
    books[id] = {"title": title, "author": author, "genre": genre, "status": "Available"}
    print(f"Added: {id} - '{title}' by {author} ({genre})")
    return id

def add_member(name, age, phone):
    global mem_id
    id = "M" + str(mem_id).zfill(3)
    mem_id += 1
    members[id] = {"name": name, "age": age, "phone": phone, "books": []}
    print(f"Registered: {id} - {name}, age {age}")
    return id

# issue and return functions - the main logic of the system
# keeping a log list to track every transaction that happens
# append is the simplest way to maintain a history of actions
# ref: https://stackoverflow.com/questions/252703/what-is-the-difference-between-pythons-list-methods-append-and-extend

def issue(mid, bid):
    if mid not in members:
        print(f"!! Member {mid} not found")
        return
    if bid not in books:
        print(f"!! Book {bid} not found")
        return
    if books[bid]["status"] != "Available":
        print(f"!! '{books[bid]['title']}' is already issued")
        return
    books[bid]["status"] = "Issued"
    members[mid]["books"].append(bid)
    log.append({"member": mid, "book": bid, "type": "issue"})
    print(f"  -> Issued '{books[bid]['title']}' to {members[mid]['name']}")

def ret(mid, bid):
    if mid not in members:
        print(f"!! Member {mid} not found")
        return
    if bid not in books:
        print(f"!! Book {bid} not found")
        return
    if bid not in members[mid]["books"]:
        print(f"!! {members[mid]['name']} doesn't have '{books[bid]['title']}'")
        return
    books[bid]["status"] = "Available"
    members[mid]["books"].remove(bid)
    log.append({"member": mid, "book": bid, "type": "return"})
    print(f"  <- Returned '{books[bid]['title']}' from {members[mid]['name']}")

# search functions - doing case insensitive partial matching using .lower()
# this way the user doesnt have to type the exact title/author name
# ref: https://stackoverflow.com/questions/3627784/case-insensitive-in

def find_by_title(word):
    word = word.lower()
    found = [(id, b) for id, b in books.items() if word in b["title"].lower()]
    if found:
        print(f"\nResults for title '{word}':")
        for id, b in found:
            print(f"  {id} | {b['title']} | {b['author']} | {b['status']}")
    else:
        print(f"Nothing found for '{word}'")

def find_by_author(word):
    word = word.lower()
    found = [(id, b) for id, b in books.items() if word in b["author"].lower()]
    if found:
        print(f"\nResults for author '{word}':")
        for id, b in found:
            print(f"  {id} | {b['title']} | {b['author']} | {b['status']}")
    else:
        print(f"Nothing found for '{word}'")

# report: available books filtered by genre
def available_in_genre(g):
    g = g.lower()
    found = [(id, b) for id, b in books.items() if b["genre"].lower() == g and b["status"] == "Available"]
    print(f"\nAvailable in '{g}':")
    for id, b in found:
        print(f"  {id} - {b['title']} by {b['author']}")
    if not found:
        print("  (none)")

# report: which members currently have books
def who_borrowed():
    print("\nMembers with books:")
    any_found = False
    for id, m in members.items():
        if m["books"]:
            any_found = True
            titles = [books[b]["title"] for b in m["books"]]
            print(f"  {id} {m['name']}: {', '.join(titles)}")
    if not any_found:
        print("  Nobody has any books right now")

# finding most popular genre by counting issues in the log
# using dict.get() to build a frequency counter manually
# ref: https://stackoverflow.com/questions/48606406/find-most-frequent-value-in-python-dictionary-value-with-maximum-count

def popular_genre():
    counts = {}
    for entry in log:
        if entry["type"] == "issue":
            g = books[entry["book"]]["genre"]
            counts[g] = counts.get(g, 0) + 1
    if not counts:
        print("No issues yet")
        return
    top = max(counts, key=counts.get)
    print(f"\nMost popular genre: {top} ({counts[top]} issues)")
    for g in sorted(counts, key=counts.get, reverse=True):
        print(f"  {g}: {counts[g]}")

# display functions for showing all records in a table format
def show_books():
    print("\n" + "-"*75)
    print(f"{'ID':<7} {'Title':<28} {'Author':<22} {'Genre':<13} {'Status'}")
    print("-"*75)
    for id, b in books.items():
        print(f"{id:<7} {b['title']:<28} {b['author']:<22} {b['genre']:<13} {b['status']}")

def show_members():
    print("\n" + "-"*60)
    print(f"{'ID':<7} {'Name':<20} {'Age':<5} {'Phone':<14} {'#Books'}")
    print("-"*60)
    for id, m in members.items():
        print(f"{id:<7} {m['name']:<20} {m['age']:<5} {m['phone']:<14} {len(m['books'])}")

def summary():
    total = len(books)
    avail = sum(1 for b in books.values() if b["status"] == "Available")
    print(f"\n{'='*40}")
    print(f" Library Summary")
    print(f"{'='*40}")
    print(f" Books: {total} (Available: {avail}, Issued: {total - avail})")
    print(f" Members: {len(members)}")
    print(f" Transactions: {len(log)}")
    print(f"{'='*40}")


# ---- running the demo below ----
# pre-loading some sample data to show the system works

print("=" * 50)
print("   CITY LIBRARY MANAGEMENT SYSTEM")
print("=" * 50)

print("\n>> Adding books...")
add_book("The God of Small Things", "Arundhati Roy", "Fiction")
add_book("Train to Pakistan", "Khushwant Singh", "Historical Fiction")
add_book("The White Tiger", "Aravind Adiga", "Fiction")
add_book("Wings of Fire", "APJ Abdul Kalam", "Autobiography")
add_book("2 States", "Chetan Bhagat", "Romance")

print("\n>> Registering members...")
add_member("Aarav Sharma", 22, "9876543210")
add_member("Priya Patel", 28, "8765432109")
add_member("Rohan Gupta", 35, "7654321098")
add_member("Sneha Iyer", 24, "6543210987")

show_books()
show_members()

print("\n>> Issuing books...")
issue("M001", "BK001")
issue("M001", "BK004")
issue("M002", "BK003")
issue("M003", "BK005")
issue("M004", "BK002")

print("\n>> Trying to issue an already-issued book...")
issue("M003", "BK001")

print("\n>> Trying invalid member...")
issue("M099", "BK004")

print("\n>> Returning a book...")
ret("M001", "BK001")

print("\n>> Trying to return a book not borrowed by this person...")
ret("M003", "BK003")

show_books()

print("\n>> Searching by title 'the'...")
find_by_title("the")

print("\n>> Searching by author 'kalam'...")
find_by_author("kalam")

available_in_genre("Fiction")
available_in_genre("Romance")

who_borrowed()
popular_genre()
summary()


# ---- interactive menu ----
# this lets you use the system dynamically without hardcoding anything

def menu():
    while True:
        print("\n" + "-"*40)
        print("  MENU")
        print("-"*40)
        print("  1. Add a book")
        print("  2. Register a member")
        print("  3. Issue a book")
        print("  4. Return a book")
        print("  5. Search by title")
        print("  6. Search by author")
        print("  7. Available books by genre")
        print("  8. Members with books")
        print("  9. Most popular genre")
        print(" 10. Show all books")
        print(" 11. Show all members")
        print(" 12. Library summary")
        print("  0. Exit")
        print("-"*40)

        choice = input("Enter choice: ").strip()

        if choice == "1":
            t = input("  Title: ")
            a = input("  Author: ")
            g = input("  Genre: ")
            add_book(t, a, g)
        elif choice == "2":
            n = input("  Name: ")
            age = input("  Age: ")
            ph = input("  Phone: ")
            add_member(n, int(age), ph)
        elif choice == "3":
            mid = input("  Member ID: ")
            bid = input("  Book ID: ")
            issue(mid, bid)
        elif choice == "4":
            mid = input("  Member ID: ")
            bid = input("  Book ID: ")
            ret(mid, bid)
        elif choice == "5":
            w = input("  Search word: ")
            find_by_title(w)
        elif choice == "6":
            w = input("  Search word: ")
            find_by_author(w)
        elif choice == "7":
            g = input("  Genre: ")
            available_in_genre(g)
        elif choice == "8":
            who_borrowed()
        elif choice == "9":
            popular_genre()
        elif choice == "10":
            show_books()
        elif choice == "11":
            show_members()
        elif choice == "12":
            summary()
        elif choice == "0":
            print("Bye!")
            break
        else:
            print("!! Invalid choice, try again")

# uncomment the line below to run the interactive menu:
# menu()
