## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-05-18 - [Optimize DB Commits in Backend Endpoints]
**Learning:** [Redundant `db.refresh()` and `db.commit()` calls sequentially block the execution thread for unnecessary DB I/O round trips and negate lazy-load query optimizations. SQLModel sets `expire_on_commit=True` by default.]
**Action:** [Consolidate database insertions and updates by replacing multiple `db.commit()`/`db.refresh()` calls within functions or loops with batched database operations. Defer the commit to the end of the endpoint logic, using `db.flush()` when interim entity IDs are required for foreign key resolution.]
