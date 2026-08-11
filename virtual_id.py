import os
import subprocess
import sys
import shutil

print("Instalando dependências...")

def executar(comando, mostrar_saida=False, ignorar_erro=False):
    """Executa um comando, com opção de mostrar saída e ignorar falhas."""
    try:
        if mostrar_saida:
            subprocess.run(comando, check=True)
        else:
            subprocess.run(comando, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    except subprocess.CalledProcessError as e:
        if ignorar_erro:
            print(f"⚠️  Aviso: {' '.join(comando)} falhou (código {e.returncode}) – continuando...")
        else:
            print(f"❌ Erro ao executar: {' '.join(comando)}")
            raise

def is_termux():
    return shutil.which("pkg") is not None

def python_version():
    return sys.version_info

# ---------- 1. Sistema (Termux) ----------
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

# ---------- 2. Atualiza o pip ----------
print("  → Atualizando pip...")
executar([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], ignorar_erro=True)

# ---------- 3. Prepara comando pip com flags adequadas ----------
pip_cmd = [sys.executable, "-m", "pip", "install", "--no-cache-dir"]
if python_version() >= (3, 14):
    pip_cmd.append("--break-system-packages")

# ---------- 4. Instala pacotes com fallbacks inteligentes ----------
# Lista de pacotes principais
pacotes = ["discord.py", "psutil", "numpy", "cryptography"]

def instalar_pacote(nome):
    """Tenta instalar um pacote, com fallbacks específicos."""
    print(f"  → Instalando {nome}...")

    # Tenta com versão específica (para garantir compatibilidade)
    if nome == "discord.py":
        pkg = "discord.py>=2.3.2"
    elif nome == "cryptography":
        pkg = "cryptography>=39.0.0"
    elif nome == "psutil":
        pkg = "psutil>=5.9.0"
    elif nome == "numpy":
        pkg = "numpy>=1.24.0"
    else:
        pkg = nome

    try:
        executar(pip_cmd + [pkg])
        return True
    except:
        # Fallback 1: tentar sem versão fixa
        print(f"    → Tentando {nome} (sem versão fixa)...")
        try:
            executar(pip_cmd + [nome])
            return True
        except:
            # Fallback específico para cada pacote
            if nome == "cryptography":
                print("    → Cryptography falhou. Verificando dependências do sistema...")
                if is_termux():
                    # Reforça a instalação do Rust e OpenSSL
                    executar(["pkg", "install", "-y", "rust", "openssl", "libffi"], ignorar_erro=True)
                # Tenta instalar com --no-deps (pode ajudar em alguns casos)
                try:
                    executar(pip_cmd + ["--no-deps", "cryptography"])
                    return True
                except:
                    print("    ❌ Cryptography não foi instalada. O bot pode não funcionar.")
                    return False

            elif nome == "discord.py":
                print("    → Discord.py falhou. Instalando aiohttp primeiro...")
                try:
                    # Instala aiohttp (dependência principal)
                    executar(pip_cmd + ["aiohttp"])
                    # Depois tenta discord.py novamente
                    executar(pip_cmd + ["discord.py"])
                    return True
                except:
                    # Última tentativa: instalar discord.py com --no-deps
                    try:
                        executar(pip_cmd + ["--no-deps", "discord.py"])
                        return True
                    except:
                        print("    ❌ Discord.py não foi instalado. O bot não funcionará.")
                        return False
            else:
                # Para psutil/numpy: tentar com --no-deps
                try:
                    executar(pip_cmd + ["--no-deps", nome])
                    return True
                except:
                    print(f"    ❌ {nome} não foi instalado.")
                    return False

# Instala cada pacote
for pkg in pacotes:
    instalar_pacote(pkg)

# ---------- 5. Remove este script ----------
if os.path.exists(__file__):
    try:
        os.remove(__file__)
        print("  → Script de instalação removido.")
    except OSError:
        pass

# ---------- 6. Executa config.py ----------
config_path = os.path.join(os.path.dirname(__file__), "config.py")
if not os.path.isfile(config_path):
    print("❌ Erro: config.py não encontrado.")
    sys.exit(1)

print("  → Iniciando config.py...")
subprocess.run([sys.executable, config_path], check=True)
