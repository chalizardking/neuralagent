## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-05-18 - Consolidate loop-based Database Commits
**Learning:** Calling `db.commit()` and `db.refresh()` inside loops creates significant N+1 overhead in database transactions, slowing down request processing significantly when iterating over collections.
**Action:** Always collect objects in lists when processing multiple items and use `db.add_all(items)` followed by a single `db.commit()` outside the loop. Avoid `db.refresh()` unless the generated DB IDs are explicitly needed inside the iteration.
