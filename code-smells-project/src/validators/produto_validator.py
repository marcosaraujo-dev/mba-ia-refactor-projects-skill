"""Validação de produto, compartilhada entre criação e atualização."""
from src.constants import CATEGORIA_PADRAO, CATEGORIAS_VALIDAS, NOME_PRODUTO_MAXIMO, NOME_PRODUTO_MINIMO
from src.errors import ValidationError
from src.validators.common import MENSAGEM_DADOS_INVALIDOS, como_inteiro, eh_numero

CAMPOS_OBRIGATORIOS = (
    ("nome", "Nome é obrigatório"),
    ("preco", "Preço é obrigatório"),
    ("estoque", "Estoque é obrigatório"),
)


def validar_produto(dados):
    """A ordem das checagens define qual mensagem o cliente recebe."""
    if not dados or not isinstance(dados, (dict, list, str)):
        raise ValidationError(MENSAGEM_DADOS_INVALIDOS)
    for campo, mensagem in CAMPOS_OBRIGATORIOS:
        if campo not in dados:
            raise ValidationError(mensagem)
    if not isinstance(dados, dict):
        raise ValidationError(MENSAGEM_DADOS_INVALIDOS)

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    categoria = dados.get("categoria", CATEGORIA_PADRAO)

    # primeiro as rejeições que já existiam, na ordem original
    if _negativo(preco):
        raise ValidationError("Preço não pode ser negativo")
    if _negativo(dados["estoque"]):
        raise ValidationError("Estoque não pode ser negativo")
    if isinstance(nome, (str, list, dict)):
        if len(nome) < NOME_PRODUTO_MINIMO:
            raise ValidationError("Nome muito curto")
        if len(nome) > NOME_PRODUTO_MAXIMO:
            raise ValidationError("Nome muito longo")
    if categoria not in CATEGORIAS_VALIDAS:
        raise ValidationError("Categoria inválida. Válidas: " + str(list(CATEGORIAS_VALIDAS)))

    # depois os tipos que antes causavam erro 500 ou gravavam dado inválido
    if not eh_numero(preco):
        raise ValidationError("Preço inválido")
    estoque = como_inteiro(dados["estoque"])
    if estoque is None:
        raise ValidationError("Estoque inválido")
    if not isinstance(nome, str):
        raise ValidationError("Nome inválido")
    if not isinstance(descricao, str):
        raise ValidationError("Descrição inválida")

    return {"nome": nome, "descricao": descricao, "preco": preco, "estoque": estoque, "categoria": categoria}


def _negativo(valor):
    return isinstance(valor, (int, float)) and valor < 0


def validar_faixa_de_preco(valor, campo):
    """Converte um filtro de preço da query string; vazio significa sem filtro."""
    if not valor:
        return None
    try:
        numero = float(valor)
    except ValueError:
        numero = None
    if numero is None or not eh_numero(numero):
        raise ValidationError(campo + " inválido")
    return numero
