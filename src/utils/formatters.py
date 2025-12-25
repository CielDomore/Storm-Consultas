"""
Formatadores de dados para exibição
"""
from datetime import datetime, date
from typing import Optional, Any
import json


def safe_str(value: Any, default: str = "—") -> str:
    """Converte valor para string segura"""
    if value is None or value == "":
        return default
    return str(value)


def safe_int(value: Any, default: int = 0) -> int:
    """Converte valor para inteiro seguro"""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_float(value: Any, default: float = 0.0) -> float:
    """Converte valor para float seguro"""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def parse_date(date_str: str) -> Optional[date]:
    """
    Parse de data com múltiplos formatos suportados
    """
    if not date_str:
        return None
    
    formats = [
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%d/%m/%Y",
        "%d/%m/%Y %H:%M:%S",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str[:19], fmt).date()
        except (ValueError, IndexError):
            continue
    
    # Tenta ISO com timezone
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00")).date()
    except (ValueError, AttributeError):
        return None


def format_date_br(date_str: str) -> str:
    """Formata data no padrão brasileiro DD/MM/YYYY"""
    dt = parse_date(date_str)
    return dt.strftime("%d/%m/%Y") if dt else (date_str or "—")


def calculate_age(date_str: str) -> Optional[int]:
    """Calcula idade a partir de data de nascimento"""
    dt = parse_date(date_str)
    if not dt:
        return None
    
    today = date.today()
    years = today.year - dt.year
    
    if (today.month, today.day) < (dt.month, dt.day):
        years -= 1
    
    return max(0, years)


def format_currency(value: Any) -> str:
    """Formata valor como moeda brasileira"""
    try:
        num = float(value)
        return f"R$ {num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return safe_str(value)


def format_json_pretty(data: Any, indent: int = 2) -> str:
    """Formata JSON de forma legível"""
    try:
        return json.dumps(data, ensure_ascii=False, indent=indent)
    except (TypeError, ValueError):
        return str(data)


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Trunca texto longo"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def format_file_size(bytes_size: int) -> str:
    """Formata tamanho de arquivo"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} TB"
