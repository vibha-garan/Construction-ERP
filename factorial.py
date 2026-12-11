import ollama

p = "Write a Python function factorial(n)."
r = ollama.generate(model="qwen2.5-coder:7b", prompt=p)
code = r["response"].replace("```python", "").replace("```", "").strip()

ns = {}
exec(code, ns)

for n, e in [(5, 120), (0, 1), (4, 24)]:
    print("PASS" if ns["factorial"](n) == e else "FAIL")