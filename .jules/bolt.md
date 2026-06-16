## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-06-16 - Use `random.choices` over list comprehension for random strings
**Learning:** `random.choices(population, k=size)` is an order of magnitude faster than iterating with list comprehensions `[random.choice(population) for _ in range(size)]` in Python, because it is natively implemented in C.
**Action:** When performing bulk random generation operations like token or ID generation, prefer `random.choices(population, k=size)` over Python-level loops with `random.choice`.
