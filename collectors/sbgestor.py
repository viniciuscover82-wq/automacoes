import logging
from datetime import datetime, date

logger = logging.getLogger(__name__)


class SBGestorCollector:
    """Coleta dados financeiros do banco Firebird do SB Gestor"""

    def __init__(self, host, database, user, password, port=3050, charset='WIN1252'):
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.port = port
        self.charset = charset
        self._connection = None
        self._tabelas = {}  # cache dos nomes reais das tabelas

    def _conectar(self):
        """Estabelece conexão com o banco Firebird"""
        try:
            import firebird.driver as fdb
            self._connection = fdb.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                port=self.port,
                charset=self.charset,
            )
            logger.info("Conexão com Firebird estabelecida com sucesso")
            return True
        except ImportError:
            logger.error("Biblioteca firebird-driver não instalada. Execute: pip install firebird-driver")
            return False
        except Exception as e:
            logger.error(f"Erro ao conectar ao Firebird: {e}")
            return False

    def _desconectar(self):
        if self._connection:
            try:
                self._connection.close()
            except Exception:
                pass
            self._connection = None

    def _executar_query(self, sql, params=None):
        """Executa uma query e retorna os resultados"""
        try:
            cursor = self._connection.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor.fetchall(), [desc[0] for desc in cursor.description]
        except Exception as e:
            logger.warning(f"Erro ao executar query: {e}\nSQL: {sql}")
            return [], []

    def listar_tabelas(self):
        """Lista todas as tabelas do banco para identificar a estrutura real"""
        sql = """
            SELECT RDB$RELATION_NAME
            FROM RDB$RELATIONS
            WHERE RDB$SYSTEM_FLAG = 0
            AND RDB$VIEW_BLR IS NULL
            ORDER BY RDB$RELATION_NAME
        """
        rows, _ = self._executar_query(sql)
        return [row[0].strip() for row in rows]

    def _buscar_tabela(self, palavras_chave):
        """Busca o nome real de uma tabela com base em palavras-chave"""
        tabelas = self.listar_tabelas()
        for palavra in palavras_chave:
            for tabela in tabelas:
                if palavra.upper() in tabela.upper():
                    return tabela
        return None

    def _listar_colunas(self, tabela):
        """Lista as colunas de uma tabela"""
        sql = f"""
            SELECT RDB$FIELD_NAME
            FROM RDB$RELATION_FIELDS
            WHERE RDB$RELATION_NAME = '{tabela.upper()}'
            ORDER BY RDB$FIELD_POSITION
        """
        rows, _ = self._executar_query(sql)
        return [row[0].strip() for row in rows]

    def _buscar_coluna(self, tabela, palavras_chave):
        """Busca o nome real de uma coluna com base em palavras-chave"""
        colunas = self._listar_colunas(tabela)
        for palavra in palavras_chave:
            for coluna in colunas:
                if palavra.upper() in coluna.upper():
                    return coluna
        return None

    def _coletar_vendas(self):
        """Coleta total de vendas do dia e do mês"""
        resultado = {
            'vendas_hoje': 0.0,
            'vendas_mes': 0.0,
            'qtd_vendas_hoje': 0,
            'disponivel': False,
            'erro': None
        }
        try:
            tabela = self._buscar_tabela(['VENDA', 'PEDIDO', 'NOTA', 'NFE', 'NF_SAIDA', 'SAIDA'])
            if not tabela:
                resultado['erro'] = 'Tabela de vendas não encontrada'
                return resultado

            col_valor = self._buscar_coluna(tabela, ['VALOR_TOTAL', 'TOTAL', 'VLR_TOTAL', 'VALOR'])
            col_data = self._buscar_coluna(tabela, ['DATA_VENDA', 'DATA_EMISSAO', 'DT_VENDA', 'DATA', 'DT_EMISSAO'])
            col_situacao = self._buscar_coluna(tabela, ['SITUACAO', 'STATUS', 'CANCELADO', 'ATIVO'])

            if not col_valor or not col_data:
                resultado['erro'] = f'Colunas essenciais não encontradas na tabela {tabela}'
                return resultado

            filtro_cancelado = f"AND {col_situacao} <> 'C'" if col_situacao else ""

            # Vendas do dia
            sql_hoje = f"""
                SELECT COUNT(*), COALESCE(SUM({col_valor}), 0)
                FROM {tabela}
                WHERE CAST({col_data} AS DATE) = CURRENT_DATE
                {filtro_cancelado}
            """
            rows, _ = self._executar_query(sql_hoje)
            if rows:
                resultado['qtd_vendas_hoje'] = int(rows[0][0] or 0)
                resultado['vendas_hoje'] = float(rows[0][1] or 0)

            # Vendas do mês
            sql_mes = f"""
                SELECT COALESCE(SUM({col_valor}), 0)
                FROM {tabela}
                WHERE EXTRACT(MONTH FROM {col_data}) = EXTRACT(MONTH FROM CURRENT_DATE)
                AND EXTRACT(YEAR FROM {col_data}) = EXTRACT(YEAR FROM CURRENT_DATE)
                {filtro_cancelado}
            """
            rows, _ = self._executar_query(sql_mes)
            if rows:
                resultado['vendas_mes'] = float(rows[0][0] or 0)

            resultado['disponivel'] = True
            resultado['tabela'] = tabela
        except Exception as e:
            resultado['erro'] = str(e)
            logger.error(f"Erro ao coletar vendas: {e}")
        return resultado

    def _coletar_compras(self):
        """Coleta total de compras do dia e do mês"""
        resultado = {
            'compras_hoje': 0.0,
            'compras_mes': 0.0,
            'qtd_compras_hoje': 0,
            'disponivel': False,
            'erro': None
        }
        try:
            tabela = self._buscar_tabela(['COMPRA', 'NF_ENTRADA', 'ENTRADA', 'NFE_ENTRADA', 'PEDIDO_COMPRA'])
            if not tabela:
                resultado['erro'] = 'Tabela de compras não encontrada'
                return resultado

            col_valor = self._buscar_coluna(tabela, ['VALOR_TOTAL', 'TOTAL', 'VLR_TOTAL', 'VALOR'])
            col_data = self._buscar_coluna(tabela, ['DATA_COMPRA', 'DATA_EMISSAO', 'DT_ENTRADA', 'DATA', 'DT_COMPRA'])

            if not col_valor or not col_data:
                resultado['erro'] = f'Colunas essenciais não encontradas na tabela {tabela}'
                return resultado

            sql_hoje = f"""
                SELECT COUNT(*), COALESCE(SUM({col_valor}), 0)
                FROM {tabela}
                WHERE CAST({col_data} AS DATE) = CURRENT_DATE
            """
            rows, _ = self._executar_query(sql_hoje)
            if rows:
                resultado['qtd_compras_hoje'] = int(rows[0][0] or 0)
                resultado['compras_hoje'] = float(rows[0][1] or 0)

            sql_mes = f"""
                SELECT COALESCE(SUM({col_valor}), 0)
                FROM {tabela}
                WHERE EXTRACT(MONTH FROM {col_data}) = EXTRACT(MONTH FROM CURRENT_DATE)
                AND EXTRACT(YEAR FROM {col_data}) = EXTRACT(YEAR FROM CURRENT_DATE)
            """
            rows, _ = self._executar_query(sql_mes)
            if rows:
                resultado['compras_mes'] = float(rows[0][0] or 0)

            resultado['disponivel'] = True
            resultado['tabela'] = tabela
        except Exception as e:
            resultado['erro'] = str(e)
            logger.error(f"Erro ao coletar compras: {e}")
        return resultado

    def _coletar_contas_receber(self):
        """Coleta contas a receber em aberto"""
        resultado = {
            'total_aberto': 0.0,
            'total_vencido': 0.0,
            'total_a_vencer': 0.0,
            'qtd_titulos': 0,
            'disponivel': False,
            'erro': None
        }
        try:
            tabela = self._buscar_tabela(['CONTAS_RECEBER', 'RECEBER', 'CR_', 'TITULO_RECEBER', 'DUPLICATA_RECEBER'])
            if not tabela:
                resultado['erro'] = 'Tabela de contas a receber não encontrada'
                return resultado

            col_valor = self._buscar_coluna(tabela, ['VALOR', 'VLR_PARCELA', 'VLR_TITULO', 'SALDO'])
            col_vencto = self._buscar_coluna(tabela, ['VENCIMENTO', 'DT_VENCIMENTO', 'DATA_VENCIMENTO', 'VENCTO'])
            col_situacao = self._buscar_coluna(tabela, ['SITUACAO', 'STATUS', 'PAGO', 'BAIXADO'])

            if not col_valor or not col_vencto:
                resultado['erro'] = f'Colunas essenciais não encontradas na tabela {tabela}'
                return resultado

            filtro_aberto = f"AND ({col_situacao} = 'A' OR {col_situacao} = '0' OR {col_situacao} IS NULL)" if col_situacao else ""

            sql = f"""
                SELECT
                    COUNT(*),
                    COALESCE(SUM({col_valor}), 0),
                    COALESCE(SUM(CASE WHEN {col_vencto} < CURRENT_DATE THEN {col_valor} ELSE 0 END), 0),
                    COALESCE(SUM(CASE WHEN {col_vencto} >= CURRENT_DATE THEN {col_valor} ELSE 0 END), 0)
                FROM {tabela}
                WHERE 1=1
                {filtro_aberto}
            """
            rows, _ = self._executar_query(sql)
            if rows:
                resultado['qtd_titulos'] = int(rows[0][0] or 0)
                resultado['total_aberto'] = float(rows[0][1] or 0)
                resultado['total_vencido'] = float(rows[0][2] or 0)
                resultado['total_a_vencer'] = float(rows[0][3] or 0)

            resultado['disponivel'] = True
            resultado['tabela'] = tabela
        except Exception as e:
            resultado['erro'] = str(e)
            logger.error(f"Erro ao coletar contas a receber: {e}")
        return resultado

    def _coletar_contas_pagar(self):
        """Coleta contas a pagar em aberto"""
        resultado = {
            'total_aberto': 0.0,
            'total_vencido': 0.0,
            'total_a_vencer': 0.0,
            'qtd_titulos': 0,
            'disponivel': False,
            'erro': None
        }
        try:
            tabela = self._buscar_tabela(['CONTAS_PAGAR', 'PAGAR', 'CP_', 'TITULO_PAGAR', 'DUPLICATA_PAGAR'])
            if not tabela:
                resultado['erro'] = 'Tabela de contas a pagar não encontrada'
                return resultado

            col_valor = self._buscar_coluna(tabela, ['VALOR', 'VLR_PARCELA', 'VLR_TITULO', 'SALDO'])
            col_vencto = self._buscar_coluna(tabela, ['VENCIMENTO', 'DT_VENCIMENTO', 'DATA_VENCIMENTO', 'VENCTO'])
            col_situacao = self._buscar_coluna(tabela, ['SITUACAO', 'STATUS', 'PAGO', 'BAIXADO'])

            if not col_valor or not col_vencto:
                resultado['erro'] = f'Colunas essenciais não encontradas na tabela {tabela}'
                return resultado

            filtro_aberto = f"AND ({col_situacao} = 'A' OR {col_situacao} = '0' OR {col_situacao} IS NULL)" if col_situacao else ""

            sql = f"""
                SELECT
                    COUNT(*),
                    COALESCE(SUM({col_valor}), 0),
                    COALESCE(SUM(CASE WHEN {col_vencto} < CURRENT_DATE THEN {col_valor} ELSE 0 END), 0),
                    COALESCE(SUM(CASE WHEN {col_vencto} >= CURRENT_DATE THEN {col_valor} ELSE 0 END), 0)
                FROM {tabela}
                WHERE 1=1
                {filtro_aberto}
            """
            rows, _ = self._executar_query(sql)
            if rows:
                resultado['qtd_titulos'] = int(rows[0][0] or 0)
                resultado['total_aberto'] = float(rows[0][1] or 0)
                resultado['total_vencido'] = float(rows[0][2] or 0)
                resultado['total_a_vencer'] = float(rows[0][3] or 0)

            resultado['disponivel'] = True
            resultado['tabela'] = tabela
        except Exception as e:
            resultado['erro'] = str(e)
            logger.error(f"Erro ao coletar contas a pagar: {e}")
        return resultado

    def coletar_dados(self):
        """Coleta todos os dados financeiros e retorna dicionário consolidado"""
        if not self._conectar():
            return None

        try:
            logger.info("Coletando dados do SB Gestor...")
            vendas = self._coletar_vendas()
            compras = self._coletar_compras()
            contas_receber = self._coletar_contas_receber()
            contas_pagar = self._coletar_contas_pagar()

            # Calcula saldo de fluxo de caixa
            saldo_hoje = vendas.get('vendas_hoje', 0) - compras.get('compras_hoje', 0)
            saldo_mes = vendas.get('vendas_mes', 0) - compras.get('compras_mes', 0)
            saldo_liquido = contas_receber.get('total_aberto', 0) - contas_pagar.get('total_aberto', 0)

            dados = {
                'updated_at': datetime.now().strftime('%d/%m/%Y %H:%M'),
                'vendas': vendas,
                'compras': compras,
                'contas_receber': contas_receber,
                'contas_pagar': contas_pagar,
                'resumo': {
                    'saldo_hoje': saldo_hoje,
                    'saldo_mes': saldo_mes,
                    'saldo_liquido_total': saldo_liquido,
                }
            }

            logger.info("Dados do SB Gestor coletados com sucesso")
            return dados

        except Exception as e:
            logger.error(f"Erro ao coletar dados do SB Gestor: {e}")
            return None
        finally:
            self._desconectar()
