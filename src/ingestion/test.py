from pathlib import Path

file_path = Path(__file__)
file_path = str(file_path / "data")
print(file_path)
