"""
Script de instalação e verificação de dependências
"""
import sys
import subprocess
from pathlib import Path


def check_python_version():
    """Verifica versão do Python"""
    print("🔍 Verificando versão do Python...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print(f"❌ Python {version.major}.{version.minor} detectado")
        print("⚠️  É necessário Python 3.10 ou superior")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} OK")
    return True


def install_requirements():
    """Instala dependências"""
    print("\n📦 Instalando dependências...")
    
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ Arquivo requirements.txt não encontrado")
        return False
    
    try:
        subprocess.check_call([
            sys.executable,
            "-m",
            "pip",
            "install",
            "-q",
            "--upgrade",
            "pip"
        ])
        
        subprocess.check_call([
            sys.executable,
            "-m",
            "pip",
            "install",
            "-q",
            "-r",
            str(requirements_file)
        ])
        
        print("✅ Dependências instaladas com sucesso")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências: {e}")
        return False


def verify_imports():
    """Verifica se as importações funcionam"""
    print("\n🔍 Verificando imports...")
    
    try:
        import PyQt6
        print("✅ PyQt6 OK")
        
        import requests
        print("✅ requests OK")
        
        return True
        
    except ImportError as e:
        print(f"❌ Erro ao importar: {e}")
        return False


def create_directories():
    """Cria diretórios necessários"""
    print("\n📁 Criando diretórios...")
    
    base_dir = Path(__file__).parent
    
    directories = [
        base_dir / "logs",
        base_dir / "data",
        base_dir / "assets"
    ]
    
    for directory in directories:
        directory.mkdir(exist_ok=True)
        print(f"  ✅ {directory.name}/")
    
    return True


def main():
    """Função principal"""
    print("=" * 50)
    print("  StormConsultas 2.0 - Setup")
    print("  Sistema Profissional de Consultas")
    print("=" * 50)
    print()
    
    # Verifica Python
    if not check_python_version():
        sys.exit(1)
    
    # Instala dependências
    if not install_requirements():
        sys.exit(1)
    
    # Verifica imports
    if not verify_imports():
        print("\n⚠️  Tente instalar manualmente:")
        print("    pip install -r requirements.txt")
        sys.exit(1)
    
    # Cria diretórios
    if not create_directories():
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("✅ Setup concluído com sucesso!")
    print("=" * 50)
    print()
    print("🚀 Para iniciar a aplicação, execute:")
    print()
    print("   python app.py")
    print()
    print("📚 Para mais informações, leia:")
    print("   - README.md (Documentação completa)")
    print("   - QUICKSTART.md (Guia rápido)")
    print()


if __name__ == "__main__":
    main()
