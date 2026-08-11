import os
import subprocess
import sys
import shutil

print("Instalando dependências...")

def executar(comando, mostrar_saida=False):
    """Executa um comando, com opção de mostrar saída em caso de erro."""
    try:
        if mostrar_saida:
            subprocess.run(comando, check=True)
        else:
            subprocess.run(comando, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Erro ao executar: {' '.join(comando)}")
        print(f"   Código de retorno: {e.returncode}")
        raise  # repassa para tratamento superior

def is_termux():
    """Verifica se está rodando no Termux (Android)."""
    return shutil.which("pkg") is not None

def python_version():
    return sys.version_info

# ---------- 1. Dependências do sistema (somente Termux) ----------
if is_termux():
    print("  → Atualizando pacotes do sistema...")
    executar(["pkg", "update", "-y"])
    executar(["pkg", "upgrade", "-y"])
    print("  → Instalando ferramentas de compilação...")
    executar([
        "pkg", "install", "-y",
        "python", "rust", "binutils",
        "openssl", "libffi", "termux-api"
    ])

# ---------- 2. Dependências Python (compatíveis com todas as versões) ----------
pip_cmd = [sys.executable, "-m", "pip", "install", "--upgrade", "--no-cache-dir"]

# Para Python 3.14+, o pip exige a flag --break-system-packages
if python_version() >= (3, 14):
    pip_cmd.append("--break-system-packages")

# Lista de pacotes – usamos versões mínimas que funcionam em qualquer Python >= 3.8
packages = [
    "discord.py>=2.3.2",
    "psutil>=5.9.0",
    "numpy>=1.24.0",
    "cryptography>=39.0.0"
]

print("  → Instalando pacotes Python...")
for pkg in packages:
    try:
        executar(pip_cmd + [pkg])
    except subprocess.CalledProcessError:
        # Fallback: tenta instalar sem especificar versão
        pkg_name = pkg.split(">=")[0]
        print(f"  → Tentando instalar {pkg_name} (sem versão fixa)...")
        try:
            executar(pip_cmd + [pkg_name])
        except subprocess.CalledProcessError:
            print(f"❌ Erro crítico: não foi possível instalar {pkg_name}.")
            print("   O programa pode não funcionar corretamente. Continuando...")

# ---------- 3. Remove este script (virtual_id.py) ----------
if os.path.exists(__file__):
    try:
        os.remove(__file__)
        print("  → Script de instalação removido.")
    except OSError:
        pass  # ignora se não conseguir remover

# ---------- 4. Executa o programa principal ----------
config_path = os.path.join(os.path.dirname(__file__), "config.py")
if not os.path.isfile(config_path):
    print("❌ Erro: config.py não encontrado.")
    sys.exit(1)

print("  → Iniciando config.py...")
subprocess.run([sys.executable, config_path], check=True)
