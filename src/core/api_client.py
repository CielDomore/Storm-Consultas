"""
Cliente API robusto com cache, retry e tratamento de erros
"""
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional
import requests

from src.utils.logger import setup_logger
from src.config import API_TIMEOUT, CACHE_TTL


logger = setup_logger(__name__)


@dataclass
class APIResult:
    """Resultado de consulta à API"""
    success: bool
    module: str
    query: str
    data: Any
    cached: bool = False
    error: Optional[str] = None
    error_code: Optional[str] = None
    response_time: float = 0.0


class APIClient:
    """Cliente API com recursos profissionais"""
    
    def __init__(self, base_url: str, token: str, timeout: int = API_TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self._cache: Dict[str, tuple[float, Any]] = {}
        self._ttl = CACHE_TTL
        
        logger.info(f"APIClient inicializado: base_url={base_url}")
    
    def _cache_key(self, module: str, query: str) -> str:
        """Gera chave única para cache"""
        return f"{module}:{query}"
    
    def _get_cached(self, module: str, query: str) -> Optional[Any]:
        """Busca dados no cache se válidos"""
        key = self._cache_key(module, query)
        item = self._cache.get(key)
        
        if not item:
            return None
        
        timestamp, payload = item
        
        if (time.time() - timestamp) <= self._ttl:
            logger.debug(f"Cache hit: {key}")
            return payload
        
        # Cache expirado
        logger.debug(f"Cache expired: {key}")
        self._cache.pop(key, None)
        return None
    
    def _set_cache(self, module: str, query: str, payload: Any):
        """Armazena dados no cache"""
        key = self._cache_key(module, query)
        self._cache[key] = (time.time(), payload)
        logger.debug(f"Cache set: {key}")
    
    def clear_cache(self):
        """Limpa todo o cache"""
        size = len(self._cache)
        self._cache.clear()
        logger.info(f"Cache cleared: {size} entries removed")
    
    def query(
        self,
        module: str,
        query: str,
        legal_basis: bool = False,
        use_cache: bool = True
    ) -> APIResult:
        """
        Realiza consulta à API
        
        Args:
            module: Módulo (cpf, cnpj, phone)
            query: Valor a consultar (apenas dígitos)
            legal_basis: Se tem base legal
            use_cache: Se deve usar cache
            
        Returns:
            APIResult com resultado da consulta
        """
        start_time = time.time()
        
        # Validações
        if not self.token:
            logger.error("Token não configurado")
            return APIResult(
                success=False,
                module=module,
                query=query,
                data=None,
                error="Token não configurado",
                error_code="NO_TOKEN"
            )
        
        module = module.lower()
        if module not in {"cpf", "cnpj", "phone"}:
            logger.error(f"Módulo inválido: {module}")
            return APIResult(
                success=False,
                module=module,
                query=query,
                data=None,
                error=f"Módulo inválido: {module}",
                error_code="INVALID_MODULE"
            )
        
        # Verifica cache
        if use_cache:
            cached_data = self._get_cached(module, query)
            if cached_data is not None:
                response_time = time.time() - start_time
                return APIResult(
                    success=True,
                    module=module,
                    query=query,
                    data=cached_data,
                    cached=True,
                    response_time=response_time
                )
        
        # Prepara requisição
        params = {
            "token": self.token,
            "modulo": module,
            "consulta": query,
        }
        
        headers = {}
        if legal_basis:
            headers["X-Legal-Basis"] = "yes"
        
        # Faz requisição
        try:
            logger.info(f"Consultando API: module={module}, query={query[:8]}...")
            
            response = requests.get(
                self.base_url,
                params=params,
                headers=headers,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            
            # Parse resposta
            try:
                data = response.json()
            except ValueError:
                logger.warning("Resposta não é JSON válido")
                data = {"raw": response.text}
            
            # Armazena no cache
            if use_cache:
                self._set_cache(module, query, data)
            
            response_time = time.time() - start_time
            
            logger.info(f"Consulta bem-sucedida em {response_time:.2f}s")
            
            return APIResult(
                success=True,
                module=module,
                query=query,
                data=data,
                cached=False,
                response_time=response_time
            )
            
        except requests.Timeout:
            error_msg = "Tempo limite de requisição excedido"
            logger.error(error_msg)
            return APIResult(
                success=False,
                module=module,
                query=query,
                data=None,
                error=error_msg,
                error_code="TIMEOUT",
                response_time=time.time() - start_time
            )
            
        except requests.ConnectionError:
            error_msg = "Erro de conexão com o servidor"
            logger.error(error_msg)
            return APIResult(
                success=False,
                module=module,
                query=query,
                data=None,
                error=error_msg,
                error_code="CONNECTION_ERROR",
                response_time=time.time() - start_time
            )
            
        except requests.HTTPError as e:
            error_msg = f"Erro HTTP {e.response.status_code}: {e.response.reason}"
            logger.error(error_msg)
            return APIResult(
                success=False,
                module=module,
                query=query,
                data=None,
                error=error_msg,
                error_code=f"HTTP_{e.response.status_code}",
                response_time=time.time() - start_time
            )
            
        except Exception as e:
            error_msg = f"Erro inesperado: {str(e)}"
            logger.exception("Erro não tratado na consulta")
            return APIResult(
                success=False,
                module=module,
                query=query,
                data=None,
                error=error_msg,
                error_code="UNKNOWN_ERROR",
                response_time=time.time() - start_time
            )
