## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-06-01 - Replace SQLModel .has() with .join() for faster queries
**Learning:** Replacing SQLModel's .has() (which compiles to correlated EXISTS) with a proper .join() significantly speeds up reads (~44% in memory DB). For UPDATE queries where JOIN isn't supported across all dialects, .in_() with a subquery is the optimal approach.
**Action:** Always prefer .join() over relationship .has() filters for improved performance.
