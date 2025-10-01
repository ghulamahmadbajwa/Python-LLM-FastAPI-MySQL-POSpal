import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DIRECTORIES = {
    "app": ["__init__.py", "main.py"],
    "config": ["__init__.py", "config.py"],
    "db": ["__init__.py", "mysql_connector.py", "db.py", "humanizer.py"],
    "routes": ["__init__.py", "routes.py"],
    "schema": ["__init__.py", "schema_summary.py", "sql_generator.py"],
    "tests": ["__init__.py", "test_schema_summary.py"]
}

def create_structure():
    for dir_name, files in DIRECTORIES.items():
        dir_path = os.path.join(BASE_DIR, dir_name)
        os.makedirs(dir_path, exist_ok=True)
        for file in files:
            file_path = os.path.join(dir_path, file)
            if not os.path.exists(file_path):
                with open(file_path, 'w') as f:
                    f.write('')  # Create empty file

if __name__ == "__main__":
    create_structure()