"""Valores de domínio usados em mais de um ponto."""

CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
CATEGORIA_PADRAO = "geral"
NOME_PRODUTO_MINIMO = 2
NOME_PRODUTO_MAXIMO = 200

STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_CANCELADO = "cancelado"
STATUS_PEDIDO = (STATUS_PENDENTE, STATUS_APROVADO, "enviado", "entregue", STATUS_CANCELADO)

TIPO_ADMIN = "admin"
TIPO_CLIENTE = "cliente"

# (faturamento acima de, percentual de desconto), da maior faixa para a menor
FAIXAS_DE_DESCONTO = ((10000, 0.1), (5000, 0.05), (1000, 0.02))

# maior inteiro que o SQLite armazena
MAIOR_INTEIRO = 2**63 - 1
