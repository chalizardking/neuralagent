## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-08-23 - Optimize DB Queries by avoiding .has()
**Learning:** Using relationship `.has()` filters (correlated `EXISTS` subqueries) is inefficient. Fetching full model objects when only a subset of attributes is required wastes memory.
**Action:** Prefer `JOIN` over `.has()` filters, and select specific columns instead of fetching full objects (e.g., in `backend/routers/apps/threads.py`).
