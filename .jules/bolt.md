## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-05-23 - Batch database commits within transaction boundaries
**Learning:** Sequential statements executing multiple `db.commit()` and `db.refresh()` block the process unnecessarily due to repeated round-trips to the database and synchronization constraints.
**Action:** Always batch updates by utilizing `db.add()` alongside `db.flush()` (if immediate access to the ID is needed for foreign keys) and complete the operation with a single `db.commit()` at the end of the HTTP endpoint handler block.
