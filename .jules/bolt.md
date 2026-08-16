## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-05-25 - [Optimize SQLModel queries using JOIN and Eager Loading]
**Learning:** In SQLModel/SQLAlchemy, using `.has()` for filtering relationships generates inefficient `EXISTS` correlated subqueries. Additionally, querying parent models that include nested models in their Pydantic schemas (e.g., returning `ListThreadMessage` that contains a `ThreadTask`) triggers N+1 query problems if lazy-loading is used.
**Action:** Replace `.has()` filters with explicit `.join()` statements. For relationship serialization, append `.options(selectinload(...))` to eager-load necessary related models and completely avoid N+1 scans.
