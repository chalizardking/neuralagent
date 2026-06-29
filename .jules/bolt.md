## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-06-29 - [Consolidate `db.commit()` and `db.refresh()` calls]
**Learning:** Sequential calls to `db.commit()` and `db.refresh()` for each individual database object insertion or update inside endpoints create unnecessary database I/O overhead. Because `db.commit()` expires objects by default, accessing them later triggers lazy-load SELECTs.
**Action:** Consolidate database modifications. Use `db.add()` and `db.flush()` to retrieve auto-generated IDs when needed for intermediate foreign keys, and perform a single `db.commit()` at the end of the logical block or endpoint to improve transaction efficiency.
