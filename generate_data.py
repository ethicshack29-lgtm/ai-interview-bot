import csv
import os

# Data: List of (Answer, Score)
# Score 0: Irrelevant / I don't know
# Score 1: Poor / Vague / Incorrect keyword usage
# Score 2: Average / Partially correct / Missing depth
# Score 3: Excellent / Detailed / technically accurate

data = [
    # --- Python Basics ---
    ("I don't know.", 0),
    ("Not sure about this one.", 0),
    ("Python is a snake.", 0),
    ("Java is better.", 0),
    ("A list is just a collection.", 1),
    ("Lists are mutable sequences used to store collections of data.", 3),
    ("Tuple is like a list but you cant change it.", 2),
    ("Tuples are immutable sequences, typically used for heterogeneous data.", 3),
    ("Sets are for math.", 1),
    ("Sets are unordered collections of unique elements.", 3),
    ("Dictionary is a map.", 2),
    ("Dictionaries are key-value pairs implemented using hash tables.", 3),
    ("Lambda is a function.", 2),
    ("Lambda functions are small anonymous functions defined with the lambda keyword.", 3),
    
    # --- Memory Management ---
    ("Python deletes stuff.", 1),
    ("Python uses a private heap.", 2),
    ("Python memory management uses a private heap containing all Python objects and data structures. It also uses reference counting and a garbage collector for cyclic references.", 3),
    ("Garbage collector runs sometimes.", 2),
    ("Reference counting increases when assigned.", 3),
    
    # --- OOP ---
    ("OOP is object oriented.", 1),
    ("Classes help organize code.", 2),
    ("Object-Oriented Programming (OOP) relies on classes and objects, using principles like Inheritance, Encapsulation, Polymorphism, and Abstraction.", 3),
    ("Inheritance is where a child class derives from a parent class.", 3),
    ("Polymorphism means many forms.", 2),
    ("Polymorphism allows objects of different classes to be treated as objects of a common superclass, often through method overriding.", 3),
    ("Encapsulation hides data.", 2),
    ("Encapsulation bundles data and methods that work on that data within one unit and restricts direct access to some of an object's components.", 3),
    
    # --- Advanced Python ---
    ("Decorators add style.", 0),
    ("Decorators wrap functions.", 2),
    ("Decorators are design patterns that allow a user to add new functionality to an existing object without modifying its structure, usually using the @syntax.", 3),
    ("GIL makes python slow.", 1),
    ("The Global Interpreter Lock (GIL) is a mutex that prevents multiple native threads from executing Python bytecodes at once, mostly affecting CPU-bound programs.", 3),
    ("Generators make lists.", 1),
    ("Generators allow you to iterate over a large set of data without loading it all into memory at once, using the yield statement.", 3),
    ("Context managers use with.", 2),
    ("Context managers allow setup and teardown logic to be handled automatically, such as opening and closing files, using the 'with' statement.", 3),
    
    # --- Web / Networking ---
    ("HTTP is for websites.", 1),
    ("HTTP is a stateless protocol.", 2),
    ("Hypertext Transfer Protocol (HTTP) is an application layer protocol for transmitting hypermedia documents. It is stateless and uses methods like GET and POST.", 3),
    ("REST is an API style.", 2),
    ("REST (Representational State Transfer) is an architectural style that uses standard HTTP methods and stateless communication.", 3),
    ("TCP is safe UDP is not.", 1),
    ("TCP provides reliable, ordered, and error-checked delivery of a stream of octets. UDP is connectionless and provides no guarantees.", 3),
    
    # --- Databases ---
    ("SQL is for data.", 1),
    ("SQL is structured query language.", 2),
    ("SQL is a standard language for accessing and manipulating databases, used for relational database management systems.", 3),
    ("ACID means Atomicity Consistency Isolation Durability.", 3),
    ("Normalization makes tables smaller.", 2),
    ("Normalization is the process of organizing data in a database to reduce redundancy and improve data integrity.", 3),
    ("Index makes search fast.", 2),
    ("A database index is a data structure that improves the speed of data retrieval operations on a database table.", 3),
    
    # --- Algorithms ---
    ("Sorting puts things in order.", 1),
    ("Merge sort is n log n.", 3),
    ("Bubble sort is slow.", 2),
    ("QuickSort is a divide-and-conquer algorithm.", 3),
    ("Big O notation measures speed.", 2),
    ("Big O notation describes the limiting behavior of a function when the argument tends towards a particular value or infinity, often used to classify algorithms by their time complexity.", 3),
    
    # --- More Variations (Synthetic) ---
    ("I have no idea.", 0),
    ("Pass.", 0),
    ("List is used for arrays.", 2),
    ("Dict is faster than list for lookups.", 3),
    ("Set removes duplicates.", 3),
    ("Tuple is safer than list.", 2),
    ("__init__ is a constructor.", 2),
    ("__str__ returns string representation.", 3),
    ("Flask is a microframework.", 3),
    ("Django is a full stack framework.", 3),
    ("Pandas is for data analysis.", 3),
    ("NumPy is for math.", 2),
    ("Scikit-learn is for ML.", 3),
    ("React is a JS library.", 3),
    ("Docker containers are lightweight.", 3),
    ("Kubernetes manages containers.", 3),
    ("Git is version control.", 3),
    ("CI/CD is continuous integration.", 3),
    ("Agile is a methodology.", 2),
    ("Scrum is an agile framework.", 3),
]

# Write to CSV
file_path = 'data/dataset.csv'
header = ['answer', 'score']

with open(file_path, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(data)

print(f"Successfully generated {len(data)} training examples in {file_path}")
