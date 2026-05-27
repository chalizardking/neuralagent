## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-05-18 - Replacing SQLAlchemy .has() with Explicit JOINs
**Learning:** Using relationship methods like `.has()` generates correlated EXISTS subqueries, which are evaluated for every row and create an O(N) performance bottleneck on large datasets.
**Action:** Replace `.has()` filters with explicit `.join()` statements for SELECT queries. For UPDATE statements where JOINs aren't universally supported across SQL dialects, replace correlated filters with `.in_()` paired with a SELECT subquery to ensure operations remain O(1) with indexed columns.
