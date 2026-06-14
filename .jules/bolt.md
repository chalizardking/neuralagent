## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-05-24 - [Consolidate db.commit() in sequential inserts]
**Learning:** Multiple `db.commit()` and `db.refresh()` calls in sequential DB inserts cause significant latency due to multiple I/O transactions.
**Action:** Consolidate `db.add()` operations and use `db.flush()` for generating intermediate IDs, performing a single `db.commit()` at the end.
