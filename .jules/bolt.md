## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-05-29 - [Optimize SQLModel relationship filters]
**Learning:** Using `.has()` for relationship filtering in SQLModel/SQLAlchemy creates correlated EXISTS subqueries, leading to poor query performance (N+1-like issue).
**Action:** Replace `.has()` with `.join()` for SELECT queries, and use `.in_()` with a subquery for UPDATE queries where JOINs aren't universally supported across SQL dialects.
