import re

with open('backend/routers/aiagent/generic.py', 'r') as f:
    content = f.read()

# We will check if there are 17 occurrences of db.commit() in the original file
print("Original db.commit() count:", content.count('db.commit()'))
print("Original db.refresh() count:", content.count('db.refresh('))
