"""Runner mínimo: executa o pipeline com o coletor sintético.

Uso (ambiente definido por ``APP_ENV``; ver README)::

    python -m app.executar

Não é a CLI da Etapa 5: não há escolha de coletor nem de parâmetros. O coletor
sintético é recusado em PROD pelo próprio pipeline.
"""

import logging
import sys

from sqlalchemy.orm import Session, sessionmaker

from app.collectors.contrato import ErroColeta
from app.collectors.sintetico import ColetorSintetico
from app.db.config import ConfiguracaoInvalida
from app.db.session import create_db_engine, create_session_factory
from app.pipeline import executar_pipeline


def main(session_factory: sessionmaker[Session] | None = None) -> int:
    """Executa o coletor sintético e devolve o código de saída.

    ``0`` quando a execução termina em ``sucesso`` ou ``parcial``; ``1`` quando
    termina em ``falha`` ou não chega a executar. O status é sempre impresso.
    """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        if session_factory is None:
            session_factory = create_session_factory(create_db_engine())
        execucao = executar_pipeline(ColetorSintetico(), session_factory)
    except ConfiguracaoInvalida as erro:
        print(f"configuracao_invalida: {erro}", file=sys.stderr)
        return 1
    except ErroColeta as erro:
        print(f"coleta_falhou: {erro.categoria.value}", file=sys.stderr)
        return 1
    except ValueError as erro:
        print(f"execucao_recusada: {erro}", file=sys.stderr)
        return 1

    print(
        f"execucao_id={execucao.id} status={execucao.status} "
        f"ambiente={execucao.ambiente} total_coletadas={execucao.total_coletadas} "
        f"total_persistidas={execucao.total_persistidas}"
    )
    return 1 if execucao.status == "falha" else 0


if __name__ == "__main__":
    raise SystemExit(main())
