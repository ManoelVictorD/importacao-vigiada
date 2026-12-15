"""Importação Vigiada — assinatura válida não prova release limpa."""

from .modelos import Achado, ArquivoRelease, Release, Veredito
from .regras import comparar

__version__ = "1.0.0"
__all__ = ["Achado", "ArquivoRelease", "Release", "Veredito", "comparar", "__version__"]
