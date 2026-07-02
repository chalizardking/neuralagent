## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-07-02 - [Batch Database Commits]
**Learning:** Found a loop where `db.add()` and `db.commit()` were called inside the loop for inserting multiple records. This creates unnecessary database transaction overhead and network trips which is an N+1 issue for inserts.
**Action:** Always batch database inserts by gathering objects in a list inside the loop and using `db.add_all(list)` followed by a single `db.commit()` outside the loop.
