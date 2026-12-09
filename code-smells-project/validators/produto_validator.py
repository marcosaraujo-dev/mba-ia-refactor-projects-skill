"""Validação de produtos, compartilhada entre criar e atualizar (mesmas mensagens e ordem do original)."""
from collections import namedtuple

from constants import CATEGORIA_PADRAO, CATEGORIAS_VALIDAS, NOME_PRODUTO_MAX, NOME_PRODUTO_MIN
from exceptions import ValidationError

CAMPOS_OBRIGATORIOS = (
    ("nome", "Nome é obrigatório"),
    ("preco", "Preço é obrigatório"),
    ("estoque", "Estoque é obrigatório"),
)

DadosProduto = namedtuple("DadosProduto", "nome descricao preco estoque categoria")


def _numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _validar_tipos(dados):
    if not isinstance(dados["nome"], str):
        raise ValidationError("Nome inválido")
    if not _numero(dados["preco"]):
        raise ValidationError("Preço inválido")
    if not _numero(dados["estoque"]):
        raise ValidationError("Estoque inválido")
    if not isinstance(dados.get("descricao", ""), str):
        raise ValidationError("Descrição inválida")
    if not isinstance(dados.get("categoria", CATEGORIA_PADRAO), str):
        raise ValidationError("Categoria inválida. Válidas: " + str(CATEGORIAS_VALIDAS))


def validar_produto(dados):
    if not isinstance(dados, dict) or not dados:
        raise ValidationError("Dados inválidos")
    for campo, mensagem in CAMPOS_OBRIGATORIOS:
        if campo not in dados:
            raise ValidationError(mensagem)
    _validar_tipos(dados)

    produto = DadosProduto(
        nome=dados["nome"],
        descricao=dados.get("descricao", ""),
        preco=dados["preco"],
        estoque=dados["estoque"],
        categoria=dados.get("categoria", CATEGORIA_PADRAO),
    )
    if produto.preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if produto.estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if len(produto.nome) < NOME_PRODUTO_MIN:
        raise ValidationError("Nome muito curto")
    if len(produto.nome) > NOME_PRODUTO_MAX:
        raise ValidationError("Nome muito longo")
    if produto.categoria not in CATEGORIAS_VALIDAS:
        raise ValidationError("Categoria inválida. Válidas: " + str(CATEGORIAS_VALIDAS))
    return produto


def validar_filtros_busca(args):
    """Converte a query string de /produtos/busca; valores numéricos inválidos viram 400."""
    return {
        "termo": args.get("q", ""),
        "categoria": args.get("categoria", None),
        "preco_min": _converter_preco(args.get("preco_min", None), "Preço mínimo inválido"),
        "preco_max": _converter_preco(args.get("preco_max", None), "Preço máximo inválido"),
    }


def _converter_preco(valor, mensagem):
    if not valor:
        return valor
    try:
        return float(valor)
    except ValueError:
        raise ValidationError(mensagem)
