## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-06-11 - Replace SQLAlchemy .has() with JOINs for Performance
**Learning:** Using relationship `.has()` filters in SQLAlchemy (e.g. `Model.relation.has(...)`) compiles to a correlated `EXISTS` subquery. On large datasets, this acts as a slow row-by-row N+1 scanning operation.
**Action:** Always prefer explicit `JOIN`s (e.g. `select(A).join(B).where(...)`) over `.has()` for `SELECT` queries. For `UPDATE` statements where `JOIN`s are dialect-dependent, use an `.in_()` subquery instead.
