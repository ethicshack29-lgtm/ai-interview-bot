"""
question_generator.py
---------------------
Maps detected skills to curated (question, ideal_answer) pairs.
Selects 5-7 relevant questions for the Technical Interview phase.
Also provides generate_followup_question() for contextual follow-ups.
"""

import random

# ── Question Bank ──────────────────────────────────────────────────────────────
QUESTION_BANK = {

    # ── Python ────────────────────────────────────────────────────────────────
    "python": [
        (
            "Explain the difference between a list and a tuple in Python.",
            "A list is mutable, meaning its elements can be changed after creation, "
            "while a tuple is immutable and cannot be modified. Tuples are generally "
            "faster and used for fixed collections of items. Lists use square brackets "
            "and tuples use parentheses."
        ),
        (
            "What are Python decorators and how do they work?",
            "Decorators are functions that modify the behavior of another function "
            "without changing its source code. They use the @decorator syntax and "
            "work by wrapping the original function inside a closure, allowing you "
            "to execute code before and after the wrapped function runs."
        ),
        (
            "Explain Python's Global Interpreter Lock (GIL).",
            "The GIL is a mutex in CPython that allows only one thread to execute "
            "Python bytecode at a time, even on multi-core systems. This means "
            "CPU-bound multi-threaded programs don't achieve true parallelism. "
            "For CPU-bound tasks you can use multiprocessing instead."
        ),
        (
            "What is the difference between deep copy and shallow copy?",
            "A shallow copy creates a new object but inserts references to the "
            "original nested objects. A deep copy recursively copies all nested "
            "objects, creating completely independent copies. Python's copy module "
            "provides copy() for shallow and deepcopy() for deep copies."
        ),
        (
            "How does memory management work in Python?",
            "Python uses automatic memory management with reference counting as "
            "the primary mechanism and a cyclic garbage collector for detecting "
            "reference cycles. Objects are stored on a private heap managed by "
            "the Python memory manager."
        ),
        (
            "What are Python context managers and what is the `with` statement used for?",
            "Context managers implement __enter__ and __exit__ methods to set up "
            "and tear down resources automatically. The `with` statement ensures "
            "that setup and cleanup code runs reliably, even if exceptions occur. "
            "Common examples are file I/O (with open(...)) and database connections."
        ),
    ],

    # ── Java ──────────────────────────────────────────────────────────────────
    "java": [
        (
            "What is the difference between an abstract class and an interface in Java?",
            "An abstract class can have both abstract and concrete methods, instance "
            "variables, and constructors. An interface (pre-Java 8) can only have "
            "abstract methods and constants. From Java 8+, interfaces can also have "
            "default and static methods. A class can implement multiple interfaces "
            "but extend only one abstract class."
        ),
        (
            "Explain the concept of JVM, JRE, and JDK.",
            "JVM (Java Virtual Machine) executes bytecode and provides platform "
            "independence. JRE (Java Runtime Environment) includes JVM plus "
            "libraries needed to run Java programs. JDK (Java Development Kit) "
            "includes JRE plus development tools like the compiler (javac)."
        ),
        (
            "What is the difference between ArrayList and LinkedList in Java?",
            "ArrayList is backed by a dynamic array; it provides O(1) random access "
            "but O(n) insertions/deletions in the middle. LinkedList is a doubly "
            "linked list; it provides O(1) insertions/deletions at the ends but "
            "O(n) random access. ArrayList is preferred for frequent reads; "
            "LinkedList for frequent insertions/deletions."
        ),
    ],

    # ── JavaScript ────────────────────────────────────────────────────────────
    "javascript": [
        (
            "What is the difference between var, let, and const?",
            "var is function-scoped and hoisted, let is block-scoped and not "
            "hoisted to the top of the block, const is also block-scoped but "
            "its value cannot be reassigned after initialization. let and const "
            "were introduced in ES6."
        ),
        (
            "Explain closures in JavaScript.",
            "A closure is a function that has access to its own scope, the outer "
            "function's scope, and the global scope even after the outer function "
            "has returned. Closures allow functions to remember and access "
            "variables from their lexical scope."
        ),
        (
            "What is the event loop in JavaScript and how does asynchronous code work?",
            "JavaScript is single-threaded; the event loop enables async behavior. "
            "The call stack executes synchronous code. Async operations (setTimeout, "
            "fetch) are offloaded to Web APIs; when complete, their callbacks are "
            "placed in the task queue. The event loop sends queued callbacks to "
            "the call stack when it is empty."
        ),
        (
            "What is a Promise in JavaScript?",
            "A Promise represents a value that may be available now, in the future, "
            "or never. It has three states: pending, fulfilled, and rejected. "
            "Promises chain with .then() and .catch(), and async/await syntax "
            "builds on Promises to write asynchronous code in a synchronous style."
        ),
    ],

    # ── TypeScript ────────────────────────────────────────────────────────────
    "typescript": [
        (
            "What are the main advantages of TypeScript over JavaScript?",
            "TypeScript adds static types, interfaces, generics, and enums to "
            "JavaScript. This enables early error detection at compile time rather "
            "than runtime, better IDE assistance (autocomplete, navigation), "
            "improved refactoring safety, and self-documenting code through types."
        ),
        (
            "What is an interface in TypeScript?",
            "An interface defines a contract — it specifies the shape of an object "
            "by declaring property types and method signatures. Interfaces are "
            "erased at compile time (no runtime overhead) and support extension "
            "and implementation for OOP patterns."
        ),
    ],

    # ── Machine Learning ──────────────────────────────────────────────────────
    "machine learning": [
        (
            "What is overfitting and how can you prevent it?",
            "Overfitting occurs when a model learns the training data too well, "
            "including noise and outliers, causing poor generalization to new data. "
            "Prevention techniques include cross-validation, regularization (L1/L2), "
            "early stopping, dropout, data augmentation, and using simpler models."
        ),
        (
            "Explain the bias-variance tradeoff.",
            "Bias is the error from overly simplistic assumptions in the model, "
            "leading to underfitting. Variance is the error from being too sensitive "
            "to small fluctuations in training data, leading to overfitting. The "
            "tradeoff means reducing one often increases the other. The goal is "
            "to find the right balance for optimal generalization."
        ),
        (
            "What are precision, recall, and F1-score?",
            "Precision is the ratio of true positives to all predicted positives, "
            "measuring how many positive predictions were correct. Recall is the "
            "ratio of true positives to all actual positives, measuring how many "
            "positives were found. F1-score is the harmonic mean of precision and "
            "recall, providing a single balanced metric."
        ),
        (
            "What is the difference between bagging and boosting?",
            "Bagging (Bootstrap Aggregating) trains models in parallel on random "
            "subsets of data and averages their predictions — reducing variance. "
            "Random Forest is an example. Boosting trains models sequentially, "
            "each correcting the previous one's errors — reducing bias. Gradient "
            "Boosting and XGBoost are examples."
        ),
    ],

    # ── Deep Learning ─────────────────────────────────────────────────────────
    "deep learning": [
        (
            "What is backpropagation and why is it important?",
            "Backpropagation is an algorithm for computing gradients of the loss "
            "function with respect to network weights by applying the chain rule "
            "from the output layer back to the input. It is essential for training "
            "neural networks using gradient descent optimization."
        ),
        (
            "Explain the vanishing gradient problem.",
            "The vanishing gradient problem occurs when gradients become extremely "
            "small as they are propagated back through many layers, making it "
            "difficult for earlier layers to learn. Solutions include using ReLU "
            "activation, batch normalization, residual connections, and LSTM/GRU "
            "for recurrent networks."
        ),
        (
            "What is the difference between CNN and RNN?",
            "CNNs (Convolutional Neural Networks) are designed for spatial data "
            "like images, using convolutional filters to detect local patterns. "
            "RNNs (Recurrent Neural Networks) are designed for sequential/time-series "
            "data, maintaining a hidden state across timesteps. LSTMs and GRUs "
            "are improved RNN variants that handle long-term dependencies."
        ),
    ],

    # ── SQL / Databases ───────────────────────────────────────────────────────
    "sql": [
        (
            "What is the difference between INNER JOIN and LEFT JOIN?",
            "INNER JOIN returns only rows that have matching values in both tables. "
            "LEFT JOIN returns all rows from the left table and matching rows from "
            "the right table; if there is no match, NULL values are returned for "
            "right-table columns."
        ),
        (
            "What is database normalization?",
            "Normalization is the process of organizing data in a database to "
            "reduce redundancy and improve data integrity. It involves dividing "
            "large tables into smaller ones and defining relationships between "
            "them, following normal forms (1NF, 2NF, 3NF, BCNF)."
        ),
        (
            "What is the difference between a clustered and non-clustered index?",
            "A clustered index determines the physical order of data in the table; "
            "there can only be one per table. A non-clustered index creates a "
            "separate lookup structure pointing to the data rows. Clustered indexes "
            "are faster for range queries; non-clustered for specific lookups."
        ),
    ],

    # ── React ─────────────────────────────────────────────────────────────────
    "react": [
        (
            "What are React hooks and why were they introduced?",
            "Hooks are functions like useState and useEffect that let you use "
            "state and lifecycle features in functional components without writing "
            "classes. They were introduced in React 16.8 to simplify component "
            "logic, promote code reuse through custom hooks, and eliminate "
            "complex class component patterns."
        ),
        (
            "Explain the Virtual DOM in React.",
            "The Virtual DOM is a lightweight in-memory representation of the "
            "real DOM. When state changes, React creates a new Virtual DOM tree, "
            "diffs it with the previous one, and applies only the minimal set "
            "of changes to the real DOM, improving performance."
        ),
        (
            "What is the purpose of useEffect hook and when does it run?",
            "useEffect is used to perform side effects in functional components "
            "such as data fetching, subscriptions, or DOM manipulation. It runs "
            "after every render by default. The dependency array controls re-runs: "
            "empty [] means once after mount; [value] means whenever value changes."
        ),
    ],

    # ── Flask / FastAPI ───────────────────────────────────────────────────────
    "flask": [
        (
            "What is Flask and what are its main components?",
            "Flask is a lightweight Python web framework (micro-framework) built "
            "on Werkzeug and Jinja2. Its main components are the application "
            "factory, routing via @app.route decorators, request/response objects, "
            "Jinja2 templates, and extensions like Flask-SQLAlchemy and Flask-Login."
        ),
        (
            "How do you handle request data in Flask?",
            "Flask's request object provides access to form data (request.form), "
            "JSON body (request.get_json()), URL parameters (request.args), "
            "and file uploads (request.files). The request context is available "
            "within route handlers automatically."
        ),
    ],
    "fastapi": [
        (
            "What makes FastAPI different from Flask?",
            "FastAPI is async-first and built on Starlette and Pydantic. It "
            "automatically generates OpenAPI/Swagger documentation, provides "
            "type-based request validation, and offers significantly higher "
            "throughput via async/await. Flask is synchronous by default and "
            "requires extensions for documentation and validation."
        ),
    ],

    # ── Docker / Kubernetes ───────────────────────────────────────────────────
    "docker": [
        (
            "What is the difference between a Docker image and a container?",
            "An image is a read-only template containing the application code, "
            "runtime, libraries, and dependencies. A container is a running "
            "instance of an image—it is lightweight, isolated, and can be "
            "started, stopped, and deleted independently."
        ),
        (
            "What is Docker Compose and when would you use it?",
            "Docker Compose is a tool for defining and running multi-container "
            "Docker applications using a YAML file (docker-compose.yml). It is "
            "ideal for local development environments where you need multiple "
            "services (web, database, cache) to run together with a single command."
        ),
    ],
    "kubernetes": [
        (
            "What is Kubernetes and what problems does it solve?",
            "Kubernetes (K8s) is a container orchestration platform that automates "
            "deployment, scaling, load balancing, and self-healing of containerized "
            "applications. It solves the challenges of running containers at scale "
            "across multiple hosts, managing failures, rolling updates, and service discovery."
        ),
        (
            "What is the difference between a Pod and a Deployment in Kubernetes?",
            "A Pod is the smallest deployable unit in K8s, containing one or more "
            "containers. A Deployment manages Pods declaratively — defining how many "
            "replicas to run, handling rolling updates, and ensuring the desired state "
            "is maintained even if Pods crash."
        ),
    ],

    # ── AWS / Cloud ───────────────────────────────────────────────────────────
    "aws": [
        (
            "What are the key differences between EC2, Lambda, and ECS?",
            "EC2 provides full virtual machines that you manage yourself. "
            "Lambda is a serverless compute service that runs code in response "
            "to events with automatic scaling and you pay per invocation. "
            "ECS is a container orchestration service for running Docker "
            "containers at scale."
        ),
    ],

    # ── Data Structures / Algorithms ──────────────────────────────────────────
    "data structures": [
        (
            "Explain the difference between a stack and a queue.",
            "A stack follows LIFO (Last In First Out) principle where the last "
            "element added is the first removed. A queue follows FIFO (First In "
            "First Out) where the first element added is the first removed. "
            "Stacks are used in undo operations and recursion; queues in BFS "
            "and task scheduling."
        ),
        (
            "What is time complexity and Big O notation?",
            "Time complexity describes how the running time of an algorithm "
            "grows as input size increases. Big O notation expresses the upper "
            "bound of this growth rate. Common complexities include O(1) constant, "
            "O(log n) logarithmic, O(n) linear, O(n log n) linearithmic, "
            "O(n²) quadratic, and O(2^n) exponential."
        ),
        (
            "What is a hash table and how does it work?",
            "A hash table stores key-value pairs using a hash function to compute "
            "an index into an array of buckets. The hash function maps keys to "
            "indices in O(1) average time. Collisions (two keys mapping to same "
            "index) are handled via chaining (linked lists) or open addressing."
        ),
    ],

    # ── Git ────────────────────────────────────────────────────────────────────
    "git": [
        (
            "What is the difference between git merge and git rebase?",
            "Git merge creates a new merge commit that combines two branches, "
            "preserving the full history. Git rebase replays commits from one "
            "branch onto another, creating a linear history. Rebase results in "
            "a cleaner history but should not be used on shared/public branches."
        ),
    ],

    # ── System Design ─────────────────────────────────────────────────────────
    "system design": [
        (
            "What are microservices and how do they differ from monolithic architecture?",
            "Microservices break an application into small, independent services "
            "that communicate via APIs, each deployable and scalable independently. "
            "Monolithic architecture bundles everything into a single deployable "
            "unit. Microservices offer better scalability and fault isolation but "
            "add complexity in deployment and inter-service communication."
        ),
        (
            "How would you design a URL shortening service?",
            "Key components: API layer, URL encoding (Base62 of auto-incremented ID), "
            "a SQL/NoSQL store mapping short codes to long URLs, a cache (Redis) for "
            "hot URLs, and a redirect service returning 301/302. Consider rate limiting, "
            "analytics, expiration policies, and CDN for high throughput."
        ),
    ],

    # ── Data Science ─────────────────────────────────────────────────────────
    "data science": [
        (
            "What is the difference between correlation and causation?",
            "Correlation measures the statistical relationship between two variables — "
            "when one changes, the other tends to change. Causation means one variable "
            "directly causes the change in another. Correlation does not imply causation; "
            "confounding variables can create spurious correlations."
        ),
        (
            "How do you handle missing values in a dataset?",
            "Common strategies: delete rows/columns with too many missing values, "
            "impute with mean/median/mode for numerical data, use forward-fill or "
            "backward-fill for time series, use model-based imputation (KNN, MICE) "
            "for complex patterns, or create a binary indicator column for missingness."
        ),
    ],

    # ── General Fallback ──────────────────────────────────────────────────────
    "_general": [
        (
            "What is Object-Oriented Programming?",
            "OOP is a programming paradigm based on the concept of objects which "
            "contain data (attributes) and code (methods). Its four main principles "
            "are Encapsulation (bundling data with methods), Inheritance (creating "
            "new classes from existing ones), Polymorphism (same interface for "
            "different types), and Abstraction (hiding complex implementation details)."
        ),
        (
            "Explain the difference between TCP and UDP.",
            "TCP is a connection-oriented protocol that guarantees reliable, "
            "ordered delivery of data with error checking and flow control. "
            "UDP is connectionless, offering faster transmission without "
            "guarantees — used in streaming, gaming, and DNS where speed matters "
            "more than reliability."
        ),
        (
            "What is REST API?",
            "REST (Representational State Transfer) is an architectural style "
            "for designing networked applications. RESTful APIs use standard "
            "HTTP methods (GET, POST, PUT, DELETE), are stateless, and typically "
            "exchange data in JSON format. Each URL represents a resource."
        ),
        (
            "What is the difference between authentication and authorization?",
            "Authentication verifies WHO you are (e.g., checking username/password). "
            "Authorization determines WHAT you are allowed to do (e.g., checking "
            "roles/permissions after login). Authentication comes first; "
            "authorization depends on the authenticated identity."
        ),
    ],
}

# ── Follow-up question bank ────────────────────────────────────────────────────
# Maps skill → {score_label → follow-up question}
FOLLOWUP_BANK = {
    "python": {
        "Poor":      "Can you explain in simple terms what makes Python a dynamically typed language?",
        "Average":   "Can you describe a real Python project where you applied the concept you just mentioned?",
        "Good":      "How does Python's asyncio module differ from threading for concurrency?",
        "Excellent": "Can you walk me through how you would optimise a memory-intensive Python application?",
    },
    "machine learning": {
        "Poor":      "In your own words, what is the difference between training data and test data?",
        "Average":   "How would you choose between a linear model and a tree-based model for a problem?",
        "Good":      "Can you explain how gradient descent works mathematically?",
        "Excellent": "How would you approach detecting and mitigating model bias in a production ML system?",
    },
    "deep learning": {
        "Poor":      "What is an activation function and why do neural networks need it?",
        "Average":   "Can you explain the intuition behind convolutional layers in a CNN?",
        "Good":      "How does the attention mechanism in Transformers improve upon LSTMs?",
        "Excellent": "Walk me through designing a training pipeline for a large language model from scratch.",
    },
    "sql": {
        "Poor":      "Can you write a SELECT query to get all rows where age is greater than 25?",
        "Average":   "What does a GROUP BY clause do and when would you use HAVING?",
        "Good":      "How would you optimise a slow SQL query on a large table?",
        "Excellent": "Explain CTEs vs subqueries and when each is preferred for readability and performance.",
    },
    "javascript": {
        "Poor":      "What is the difference between undefined and null in JavaScript?",
        "Average":   "Can you explain how `this` keyword works in JavaScript?",
        "Good":      "How does the prototype chain work in JavaScript inheritance?",
        "Excellent": "Describe how you would implement a debounce function from scratch.",
    },
    "react": {
        "Poor":      "What is a React component and what are the two types?",
        "Average":   "Can you describe a situation where you would use useContext instead of props?",
        "Good":      "How would you optimise re-renders in a large React application?",
        "Excellent": "Design a custom hook for managing complex form state with validation.",
    },
    "docker": {
        "Poor":      "Why would a team choose to use Docker instead of directly running an application?",
        "Average":   "What is the purpose of a .dockerignore file?",
        "Good":      "How do Docker volumes differ from bind mounts?",
        "Excellent": "How would you secure a production Docker container image?",
    },
    "aws": {
        "Poor":      "What is the difference between on-demand and spot EC2 instances?",
        "Average":   "When would you choose an SQS queue over SNS for messaging?",
        "Good":      "How do you implement least-privilege access with IAM roles?",
        "Excellent": "Design a fault-tolerant, auto-scaling architecture for a web application on AWS.",
    },
    "data structures": {
        "Poor":      "What is an array and how does it differ from a linked list?",
        "Average":   "When would you use a binary search tree over a hash table?",
        "Good":      "Explain the time complexity of heap operations.",
        "Excellent": "How would you implement an LRU cache using existing data structures?",
    },
    "system design": {
        "Poor":      "What are the main concerns when scaling a web application?",
        "Average":   "What is a load balancer and what problem does it solve?",
        "Good":      "How would you implement caching in a high-traffic REST API?",
        "Excellent": "Design a distributed rate limiter that works across multiple servers.",
    },
    "_general": {
        "Poor":      "Can you describe how the internet works at a high level?",
        "Average":   "What is the difference between a process and a thread?",
        "Good":      "How does a relational database differ from a NoSQL database?",
        "Excellent": "Explain the CAP theorem and its real-world implications.",
    },
}


def generate_questions(skills: list, num_questions: int = 6) -> list:
    """
    Given a list of skills, select relevant (question, ideal_answer) pairs.

    Returns list of dicts with keys: question, ideal_answer, skill.
    """
    pool = []
    for skill in skills:
        if skill in QUESTION_BANK:
            for q, a in QUESTION_BANK[skill]:
                pool.append({"question": q, "ideal_answer": a, "skill": skill})

    # Fill with general if needed
    if len(pool) < num_questions:
        for q, a in QUESTION_BANK["_general"]:
            pool.append({"question": q, "ideal_answer": a, "skill": "general"})

    # Deduplicate
    seen = set()
    unique_pool = []
    for item in pool:
        if item["question"] not in seen:
            seen.add(item["question"])
            unique_pool.append(item)

    random.shuffle(unique_pool)
    return unique_pool[:num_questions]


def generate_followup_question(skill: str, score_label: str) -> str:
    """
    Return a contextual follow-up question based on the skill and
    how well the candidate answered the previous question.

    Parameters
    ----------
    skill       : str  – the skill of the question just answered
    score_label : str  – "Poor" | "Average" | "Good" | "Excellent"

    Returns
    -------
    str – the follow-up question
    """
    bank = FOLLOWUP_BANK.get(skill, FOLLOWUP_BANK["_general"])
    return bank.get(score_label, bank.get("Average", "Could you elaborate on that further?"))
