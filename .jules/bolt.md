## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-05-23 - Optimize Relationship Queries
**Learning:** Using `.has()` in SQLModel/SQLAlchemy generates correlated EXISTS subqueries which are slow. `.has()` is also not universally supported across SQL dialects for UPDATE queries.
**Action:** Always prefer explicit `.join()` for SELECT queries and `.in_()` with subqueries for UPDATE queries when filtering by related tables.
