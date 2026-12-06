import json
from pathlib import Path

from ollama import chat

ROOT = Path(r"E:\sherkat").resolve()
MEMORY_FILE = ROOT / "notes.json"
TEXT_SUFFIXES = {".txt", ".md", ".csv", ".json", ".py"}
MAX_RESULTS = 20
MAX_CHARS = 3000


def safe_path(relative: str) -> Path:
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError("Path is outside E:\\sherkat")
    return path


def list_files(subdirectory: str = ".") -> str:
    """List files and folders directly inside a folder.

    Args:
        subdirectory: Folder path relative to E:\\sherkat. Use "." for the main folder.
    """
    try:
        folder = safe_path(subdirectory)
    except ValueError as e:
        return f"Error: {e}"

    if not folder.is_dir():
        return f"Error: '{subdirectory}' is not a folder."

    items = []
    for item in sorted(folder.iterdir()):
        if item.is_dir():
            items.append(item.name + "/")
        else:
            items.append(f"{item.name} ({item.stat().st_size} bytes)")
    return "\n".join(items) or "No files found."


def search_files(query: str) -> str:
    """Search text files for lines containing a word or phrase.

    Args:
        query: Word or phrase to search for.
    """
    query = query.strip().lower()
    if not query:
        return "Error: empty search query."

    matches = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            if query in line.lower():
                matches.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()[:160]}")
                if len(matches) >= MAX_RESULTS:
                    return "\n".join(matches) + "\n[Stopped at result limit.]"
    return "\n".join(matches) or f"No results for '{query}'."


def read_file(path: str, start_line: int = 1, max_lines: int = 40) -> str:
    """Read part of a text file with line numbers.

    Args:
        path: File path relative to E:\\sherkat.
        start_line: First line to read, starting from 1.
        max_lines: Maximum number of lines to return.
    """
    try:
        file = safe_path(path)
    except ValueError as e:
        return f"Error: {e}"

    if not file.is_file() or file.suffix.lower() not in TEXT_SUFFIXES:
        return f"Error: '{path}' is not a readable text file."

    lines = file.read_text(encoding="utf-8", errors="replace").splitlines()
    start = max(int(start_line), 1)
    chunk = lines[start - 1:start - 1 + int(max_lines)]

    if not chunk:
        return f"No lines at that position. File has {len(lines)} lines."

    numbered = "\n".join(f"{start + i}: {line}" for i, line in enumerate(chunk))
    return numbered + f"\n[Lines {start}-{start + len(chunk) - 1} of {len(lines)}]"


def read_excel(path: str, sheet: str = "", max_rows: int = 10) -> str:
    """Read an Excel file and return sheet names, row/column counts, and sample rows.

    Args:
        path: Excel file path relative to E:\\sherkat, for example example.xlsx.
        sheet: Optional sheet name. Leave empty to summarize all sheets.
        max_rows: Maximum number of sample rows to return.
    """
    try:
        import pandas as pd
        file = safe_path(path)
    except ValueError as e:
        return f"Error: {e}"
    except ImportError:
        return "Error: pandas is not installed. Run: pip install pandas openpyxl"

    if not file.exists():
        return f"Error: file '{path}' does not exist."

    try:
        excel = pd.ExcelFile(file)
    except Exception as e:
        return f"Error reading Excel file: {e}"

    sheets = excel.sheet_names
    if sheet:
        if sheet not in sheets:
            return f"Error: sheet '{sheet}' not found. Available sheets: {', '.join(sheets)}"
        sheets = [sheet]

    output = [f"Excel file: {path}", f"Sheets: {', '.join(excel.sheet_names)}"]

    for sheet_name in sheets:
        df = excel.parse(sheet_name)
        output.append(f"\nSheet: {sheet_name}")
        output.append(f"Rows: {len(df)}, Columns: {len(df.columns)}")
        output.append(f"Columns: {', '.join(map(str, df.columns))}")
        sample = df.head(int(max_rows)).to_string(index=False)
        output.append("Sample rows:")
        output.append(sample[:MAX_CHARS])

    return "\n".join(output)


def remember(note: str) -> str:
    """Save a short note for future use.

    Args:
        note: A short note to save.
    """
    notes = []
    if MEMORY_FILE.exists():
        notes = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
    if note not in notes:
        notes.append(note)
    MEMORY_FILE.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
    return "Note saved."


TOOLS = {
    "list_files": list_files,
    "search_files": search_files,
    "read_file": read_file,
    "read_excel": read_excel,
    "remember": remember,
}


def run_tool(name: str, arguments: dict) -> str:
    function = TOOLS.get(name)
    if function is None:
        return f"Error: unknown tool '{name}'."
    try:
        result = function(**arguments)
        return result[:MAX_CHARS]
    except Exception as e:
        return f"Error: {e}"


def run_turn(messages: list, max_steps: int = 8) -> str:
    for _ in range(max_steps):
        response = chat(
            model = "hermes-gpu8k:latest",
            messages=messages,
            tools=list(TOOLS.values()),
            options={"temperature": 0},
        )
        messages.append(response.message)

        if not response.message.tool_calls:
            return response.message.content

        for call in response.message.tool_calls:
            print(f"[tool] {call.function.name} {call.function.arguments}")
            result = run_tool(call.function.name, call.function.arguments)
            messages.append({
                "role": "tool",
                "tool_name": call.function.name,
                "content": result,
            })

    return "Stopped: too many tool steps."


def main():
    messages = [
        {
            "role": "system",
            "content": (
                "You are a local assistant for files in E:\\sherkat. "
                "Use the provided tools. Do not invent file contents. "
                "For Excel questions, use read_excel. "
                "For text files, use list_files, search_files, and read_file. "
                "Only save a note when the user explicitly asks."
            ),
        }
    ]

    print("Assistant ready. Type 'exit' to quit.")

    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            break

        messages.append({"role": "user", "content": user_input})
        print("Agent:", run_turn(messages))


if __name__ == "__main__":
    main()
