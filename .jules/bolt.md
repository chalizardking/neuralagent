## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2026-06-25 - [Optimize SQL queries by replacing .has() with .join()]
**Learning:** The use of `.has()` in SQLAlchemy/SQLModel generates correlated EXISTS subqueries which can be slow and inefficient, especially on large tables.
**Action:** Use `.join()` and standard `.where()` filtering for `SELECT` queries, and use `.in_()` with a subquery for `UPDATE` queries since `JOIN` is not universally supported in `UPDATE` across all SQL dialects.
