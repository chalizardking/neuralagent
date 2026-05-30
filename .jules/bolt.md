## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-05-24 - [Batch DB operations to reduce I/O]
**Learning:** Performing `db.add()`, `db.commit()`, and `db.refresh()` inside a loop creates an O(n) overhead of database transactions, slowing down execution significantly, especially for iterative creations like subtasks.
**Action:** Consolidate multiple database insertions within loops by collecting objects into a list and calling `db.add_all()` followed by a single `db.commit()` outside the loop. Use `db.flush()` if interim object IDs are required to satisfy foreign key constraints.
