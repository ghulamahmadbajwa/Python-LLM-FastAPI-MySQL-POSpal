from app.schema_summary import SCHEMA_SUMMARY

print("Tables:", len(SCHEMA_SUMMARY))
k = next(iter(SCHEMA_SUMMARY))
print("First table sample:", k, "->", SCHEMA_SUMMARY[k][:10])
