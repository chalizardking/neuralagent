## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-06-23 - [Optimize relationship queries with JOIN and selectinload]
**Learning:** Using `.has()` in SQLModel/SQLAlchemy creates correlated EXISTS subqueries which can be slow. Furthermore, returning models with nested relationships without eager loading triggers N+1 queries.
**Action:** Use `.join()` instead of `.has()` for better performance, and use `.options(selectinload(...))` for relationships accessed during schema serialization to eliminate N+1 queries.
