## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-05-24 - [Batch database commits to avoid overhead]
**Learning:** Calling `db.commit()` and `db.refresh()` sequentially for each individual model insertion causes significant I/O latency and transaction overhead. Also, `db.refresh()` is often unnecessary if the auto-generated properties are not accessed again before returning the response.
**Action:** When inserting multiple models that depend on each other's IDs, use `db.add()`, then `db.flush()` to retrieve generated primary keys (without a full transaction commit), and run a single `db.commit()` at the very end.
