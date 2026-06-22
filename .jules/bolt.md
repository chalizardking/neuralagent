## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-06-22 - Batch Database Operations
**Learning:** In SQLModel/SQLAlchemy, looping through a list to add and commit individual objects (like `PlanSubtask` inside `current_subtask_request`) creates a significant N+1 query overhead.
**Action:** Always collect objects in a list inside the loop and use a single `db.add_all()` and `db.commit()` outside the loop.
