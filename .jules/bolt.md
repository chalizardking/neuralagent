## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-05-18 - Consolidate iterative commits
**Learning:** In endpoints heavily updating DB items iteratively (`backend/routers/aiagent/generic.py`), multiple `db.commit()` and `db.refresh()` calls create excessive database I/O, which is basically an N+1 write pattern causing unnecessary delays in execution.
**Action:** Always batch related ORM insertions inside a loop by using `db.add()` and then execute a single `db.commit()` after the loop.
