## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-05-24 - [Consolidate Sequential DB Commits to Avoid N+1 Transaction Overhead]
**Learning:** Found sequential and loop-based `db.commit()` operations in backend logic which cause N+1 database connection/transaction latency. Consolidating database insertions utilizing `db.add_all()` prior to a singular `db.commit()` yields substantial performance gains, reducing network roundtrip times. Additionally, combining multiple individual object `db.commit()`s into one speeds up endpoints significantly.
**Action:** Always bundle loop operations into lists for `db.add_all()` where appropriate, and combine multiple independent model updates or commits inside single execution paths into one single `db.commit()` at the end of the logical block.
