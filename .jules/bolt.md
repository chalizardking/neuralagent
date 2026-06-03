## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-06-03 - Replaced .has() with JOINs in queries
**Learning:** The relationship `.has()` filter generates correlated `EXISTS` subqueries, causing N+1 query execution issues and memory bottlenecks for heavily loaded tables.
**Action:** When filtering by related model attributes, use explicit `JOIN` with a standard `WHERE` clause instead. For `UPDATE` operations where `JOIN` syntax is dialect-dependent, utilize `.in_()` with a standard subquery instead.
