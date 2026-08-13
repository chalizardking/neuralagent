## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2025-02-18 - Replacing Correlated EXISTS with JOINs
**Learning:** In SQLModel/SQLAlchemy setups, checking relationships using `.has()` translates to a correlated `EXISTS` subquery, which can scan unnecessarily and hurt performance compared to a native `JOIN`.
**Action:** Use `.join()` for performance on relational fetches, and `.in_()` with subqueries for `UPDATE` queries instead of `.has()` to ensure dialect-compatibility and speed.
