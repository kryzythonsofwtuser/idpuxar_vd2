```python
import os
import subprocess
import sys

print("Baixando dependencias.........")

def executar(comando):
    subprocess.run(
        comando,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True
    )

# Atualiza os repositórios e pacotes
executar(["pkg", "update", "-y"])
executar(["pkg", "upgrade", "-y"])

# Dependências do Termux
executar([
    "pkg", "install", "-y",
    "python",
    "rust",
    "binutils",
    "openssl",
    "libffi",
    "termux-api"
])

# Dependências Python — versões mais recentes disponíveis
executar([
    sys.executable, "-m", "pip", "install", "--upgrade",
    "discord.py",
    "psutil",
    "numpy",
    "cryptography"
])

# Remove virtual_id.py, caso exista
if os.path.exists("virtual_id.py"):
    os.remove("virtual_id.py")

# Executa config.py
if not os.path.isfile("config.py"):
    raise FileNotFoundError("config.py não foi encontrado.")

subprocess.run(
    [sys.executable, "config.py"],
    check=True
)
```
