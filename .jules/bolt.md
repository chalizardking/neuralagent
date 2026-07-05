## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-07-06 - [Avoid `.has()` for JOIN queries]
**Learning:** Using relationship `.has()` filters in SQLModel/SQLAlchemy leads to correlated `EXISTS` subqueries, which negatively impacts query performance, especially with large datasets, compared to native `JOIN`s.
**Action:** Always prefer `.join()` over `.has()` filters for better query execution times. Additionally, use `.in_()` with a subquery for UPDATE queries where JOINs are not universally supported across SQL dialects.
