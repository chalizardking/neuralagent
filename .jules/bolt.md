## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-06-17 - Optimize SQLModel Relationship Queries
**Learning:** Using multiple `.has()` in SQLModel generates correlated EXISTS subqueries, which can be slow. Selecting full model objects when only a few fields are needed incurs unnecessary memory overhead.
**Action:** Use `.join()` instead of `.has()` for filtering across relationships, and select specific columns instead of full objects to improve performance and reduce memory usage.
