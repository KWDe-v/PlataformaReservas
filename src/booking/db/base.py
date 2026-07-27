"""Base declarativa tipada para todos os modelos ORM."""
from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Classe base para os mapeamentos ORM da aplicação.

    Concentrar os modelos numa única ``Base`` permite criar/derrubar o schema de
    forma atômica (usado tanto na inicialização quanto nos testes).
    """
