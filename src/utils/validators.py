"""
Validadores robustos para CPF, CNPJ e telefone
"""
import re
from typing import Optional, Tuple


def only_digits(s: str) -> str:
    """Extrai apenas dígitos de uma string"""
    return "".join(ch for ch in (s or "") if ch.isdigit())


def validate_cpf(cpf: str) -> Tuple[bool, Optional[str]]:
    """
    Valida CPF com dígitos verificadores
    
    Args:
        cpf: CPF a validar (com ou sem formatação)
        
    Returns:
        Tuple (válido, mensagem_erro)
    """
    digits = only_digits(cpf)
    
    if len(digits) != 11:
        return False, "CPF deve conter 11 dígitos"
    
    if len(set(digits)) == 1:
        return False, "CPF com dígitos repetidos é inválido"
    
    def calc_dv(n: str) -> int:
        s = sum(int(n[i]) * (len(n) + 1 - i) for i in range(len(n)))
        r = (s * 10) % 11
        return 0 if r == 10 else r
    
    dv1 = calc_dv(digits[:9])
    dv2 = calc_dv(digits[:10])
    
    if dv1 != int(digits[9]) or dv2 != int(digits[10]):
        return False, "Dígitos verificadores inválidos"
    
    return True, None


def validate_cnpj(cnpj: str) -> Tuple[bool, Optional[str]]:
    """
    Valida CNPJ com dígitos verificadores
    
    Args:
        cnpj: CNPJ a validar (com ou sem formatação)
        
    Returns:
        Tuple (válido, mensagem_erro)
    """
    digits = only_digits(cnpj)
    
    if len(digits) != 14:
        return False, "CNPJ deve conter 14 dígitos"
    
    if len(set(digits)) == 1:
        return False, "CNPJ com dígitos repetidos é inválido"
    
    def calc_dv(n: str, weights: list) -> int:
        s = sum(int(n[i]) * weights[i] for i in range(len(n)))
        r = s % 11
        return 0 if r < 2 else 11 - r
    
    weights1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    weights2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    
    dv1 = calc_dv(digits[:12], weights1)
    dv2 = calc_dv(digits[:13], weights2)
    
    if dv1 != int(digits[12]) or dv2 != int(digits[13]):
        return False, "Dígitos verificadores inválidos"
    
    return True, None


def validate_phone(phone: str) -> Tuple[bool, Optional[str]]:
    """
    Valida telefone brasileiro
    
    Args:
        phone: Telefone a validar (com ou sem formatação)
        
    Returns:
        Tuple (válido, mensagem_erro)
    """
    digits = only_digits(phone)
    
    if len(digits) not in (10, 11):
        return False, "Telefone deve ter 10 ou 11 dígitos (com DDD)"
    
    # Valida DDD
    ddd = int(digits[:2])
    valid_ddds = list(range(11, 100))  # DDDs válidos
    if ddd not in valid_ddds:
        return False, f"DDD {ddd} inválido"
    
    # Para 11 dígitos, o terceiro deve ser 9
    if len(digits) == 11 and digits[2] != '9':
        return False, "Número de celular deve começar com 9"
    
    return True, None


def mask_cpf(cpf: str) -> str:
    """Formata CPF com máscara 000.000.000-00"""
    d = only_digits(cpf)[:11]
    if len(d) == 11:
        return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:11]}"
    return cpf


def mask_cnpj(cnpj: str) -> str:
    """Formata CNPJ com máscara 00.000.000/0000-00"""
    d = only_digits(cnpj)[:14]
    if len(d) == 14:
        return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:14]}"
    return cnpj


def mask_phone(phone: str) -> str:
    """Formata telefone com máscara (00) 00000-0000 ou (00) 0000-0000"""
    d = only_digits(phone)
    if len(d) == 11:
        return f"({d[:2]}) {d[2:7]}-{d[7:11]}"
    elif len(d) == 10:
        return f"({d[:2]}) {d[2:6]}-{d[6:10]}"
    return phone


def unmask(value: str) -> str:
    """Remove formatação, deixando apenas dígitos"""
    return only_digits(value)
