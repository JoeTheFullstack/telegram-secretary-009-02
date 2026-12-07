import subprocess
from ollama import chat

def pwsh(command: str) -> str:
    """Run a PowerShell command and return its output.

    Args:
        command: The PowerShell command to run
    """
    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True, text=True, encoding="utf-8",
        timeout=60, cwd=r"E:\sherkat")
    return (r.stdout + r.stderr)[:3000]

TOOLS = {"pwsh": pwsh}

messages = [
    {"role": "system", "content": "You can use pwsh. Work only in E:\\sherkat."},
    {"role": "user", "content": "Create test.txt containing Hello, then read it back."},
]

for _ in range(8):
    resp = chat(model="qwen3:4b", messages=messages,
                tools=list(TOOLS.values()), options={"temperature": 0})
    messages.append(resp.message)
    if not resp.message.tool_calls:
        print(resp.message.content)
        break
    for call in resp.message.tool_calls:
        print("[tool]", call.function.name, call.function.arguments)
        out = TOOLS[call.function.name](**call.function.arguments)
        messages.append({"role": "tool",
                         "tool_name": call.function.name,
                         "content": out})
