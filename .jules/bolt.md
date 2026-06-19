## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## $(date +%Y-%m-%d) - Prevent N+1 Commit Overhead in Loops
**Learning:** Calling `db.commit()` inside a `for` loop (like when creating multiple `PlanSubtask` records) creates severe N+1 transaction overhead in FastAPI endpoints.
**Action:** Use `db.add_all()` to collect records in an array and run a single `db.commit()` after the loop to ensure atomicity and eliminate repeated DB latency.
