# ----------------------------------------------------------------------
# Dados em memória
# ----------------------------------------------------------------------
from itertools import count

produtos = []  # lista de dicionários, um por produto
vendasPeriodos = [[0,0,0,0]]
popular = {'codigoMA': 0, 'quantMA': 0, 'codigoME': 0, 'quantME': 0}

# Indicadores acumulados de vendas
estatisticas = {
    "total_vendas": 0,       # quantidade de operações de venda
    "unidades_vendidas": 0,  # total de unidades comercializadas
    "faturamento": 0.0,      # soma dos valores das vendas
    "vendaMA": 0.0,          # maior valor por venda 
    "vendaME": 0.0,          # menor
}

LINHA = "=" * 36

counter = 0

primeiro = True

# ----------------------------------------------------------------------
# Funções auxiliares (entrada de dados e formatação)
# ----------------------------------------------------------------------
def formatar_moeda(valor):
    """Formata um número em real: R$1.234,56."""
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return "R$ " + texto


def ler_texto_obrigatorio(mensagem, nome_campo):
    """Lê um texto e repete a pergunta enquanto estiver vazio."""
    while True:
        valor = input(mensagem).strip()
        if valor != "":
            return valor
        print(f"Erro: {nome_campo} deve ser informado.")


def ler_inteiro(mensagem, minimo):
    """Lê um número inteiro maior ou igual a 'minimo'."""
    while True:
        entrada = input(mensagem).strip()
        try:
            numero = int(entrada)
        except ValueError:
            print("Erro: informe um número inteiro válido.")
            continue
        if numero < minimo:
            print(f"Erro: o valor deve ser maior ou igual a {minimo}.")
        else:
            return numero


def ler_preco(mensagem):
    """Lê um número decimal maior que zero (aceita vírgula ou ponto pra separar)."""
    while True:
        entrada = input(mensagem).strip().replace(",", ".")
        try:
            numero = float(entrada)
        except ValueError:
            print("Erro: informe um valor numérico válido.")
            continue
        if numero <= 0:
            print("Erro: o preço deve ser maior que zero.")
        else:
            return numero


# ----------------------------------------------------------------------
# Funções principais
# ----------------------------------------------------------------------
def exibir_menu():
    """menu principal."""
    print()
    print("STOCKPY | MENU PRINCIPAL")
    print("1 - Cadastrar produto")
    print("2 - Listar produtos")
    print("3 - Consultar produto")
    print("4 - Registrar entrada no estoque")
    print("5 - Registrar venda")
    print("6 - Consultar produtos com estoque baixo")
    print("7 - Consultar resumo de vendas")
    print("8 - Alterar cadastro de produto")
    print("9 - Excluir produto")
    print("10 - Visualizar matriz de vendas")
    print("11 - Consultar análise estatística")
    print("12 - Consultar ranking de produtos")
    print("13 - Realizar busca recursiva")
    print("14 - Calcular valor do estoque por recursão")
    print("15 - Gerar relatório consolidado")
    print("0 - Encerrar aplicação")
    print("")

def exibir_matriz_periodo():
    """Exibe a matriz de vendas (produtos e períodos) em formato de tabela.
    """
    print("\n--- MATRIZ DE VENDAS POR PERÍODO ---")
    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        return

    cabecalho = ["Código", "Produto", "Manhã", "Tarde", "Noite", "Madrugada", "Total"]
    larguras = [8, 18, 8, 8, 8, 10, 8]

    # Linha separadora: +--------+--------+
    separador = "+" + "+".join("-" * (l + 2) for l in larguras) + "+"

    def montar_linha(celulas):
        """Formata uma linha texto à esquerda, números à direita. Isso é um metado local"""
        partes = []
        for i, celula in enumerate(celulas):
            texto = str(celula)[:larguras[i]]  # corta textos maiores que a coluna
            if i < 2:
                partes.append(f" {texto:<{larguras[i]}} ")
            else:
                partes.append(f" {texto:>{larguras[i]}} ")
        return "|" + "|".join(partes) + "|"

    print(separador)
    print(montar_linha(cabecalho))
    print(separador)

    totais_periodo = [0, 0, 0, 0]
    total_geral = 0

    for produto in produtos:
        linha_matriz = vendasPeriodos[produto["matrizID"]]
        total_produto = sum(linha_matriz)
        print(montar_linha([produto["codigo"], produto["nome"]] + linha_matriz + [total_produto]))

        # Acumula os totais de cada período (coluna)
        for j in range(4):
            totais_periodo[j] += linha_matriz[j]
        total_geral += total_produto

    print(separador)
    print(montar_linha(["", "TOTAL"] + totais_periodo + [total_geral]))
    print(separador)

def buscar_produto(codigo):
    """Localiza um produto pelo código. Retorna o dicionário ou None."""
    for produto in produtos:
        if produto["codigo"] == codigo:
            return produto
    return None


def verificar_estoque(produto):
    """Classifica a situação do estoque de um produto."""
    quantidade = produto["quantidade"]
    minimo = produto["minimo"]
    if quantidade == 0:
        return "Sem estoque"
    elif quantidade <= minimo:
        return "Estoque baixo"
    else:
        return "Estoque adequado"


def cadastrar_produto():
    """Cadastra um novo produto, validando as regras de negócio."""
    global counter
    print("\n--- CADASTRO DE PRODUTO ---")

    codigo = ler_texto_obrigatorio("Código do produto: ", "o código")
    if buscar_produto(codigo) is not None:
        print("Erro: já existe um produto cadastrado com esse código.")
        return

    nome = ler_texto_obrigatorio("Nome do produto: ", "o nome")
    categoria = ler_texto_obrigatorio("Categoria: ", "a categoria")
    preco = ler_preco("Preço unitário de venda (R$): ")
    quantidade = ler_inteiro("Quantidade inicial em estoque: ", 0)
    minimo = ler_inteiro("Quantidade mínima desejada em estoque: ", 0)


    produto = {
        "codigo": codigo,
        "nome": nome,
        "categoria": categoria,
        "preco": preco,
        "quantidade": quantidade,
        "minimo": minimo,
        "vendidas": 0,  #unidades vendidas
        "matrizID": counter,
        "faturamento": 0
    }

    produtos.append(produto)#uma lista que se adiciona dicionarios
    vendasPeriodos.append([0,0,0,0])
    print(f"Produto '{nome}' cadastrado com sucesso!")
    counter += 1

def alterar_cadastro():
    """altera cadastro."""
    print("\n--- ALTERAR CADASTRO ---")

    codigo = ler_texto_obrigatorio("Código do produto: ", "o código")
    full_codigo = buscar_produto(codigo)

    x= 0
    for produto in produtos:
        x += 1
        if produto["codigo"] == codigo:
            x -= 1
            break

    if full_codigo is None:
        print("Erro: NÃO existe um produto cadastrado com esse código.")
        return

    nome = ler_texto_obrigatorio("Nome do produto: ", "o nome")
    categoria = ler_texto_obrigatorio("Categoria: ", "a categoria")
    preco = ler_preco("Preço unitário de venda (R$): ")
    minimo = ler_inteiro("Quantidade mínima desejada em estoque: ", 0)


    produto = {
        "codigo": codigo,
        "nome": nome,
        "categoria": categoria,
        "preco": preco,
        "quantidade": full_codigo["quantidade"],
        "minimo": minimo,
        "vendidas": full_codigo["vendidas"],
        "matrizID": full_codigo["matrizID"],
        "faturamento": full_codigo["faturamento"],
    }
    produtos[x] = produto

    print(f"Produto '{nome}' alterado com sucesso!")

def del_cadastro():
    """deleta cadastro."""
    X = 0
    print("\n--- DELETAR CADASTRO ---")

    codigo = ler_texto_obrigatorio("Código do produto: ", "o codigo")
    for produto in produtos:
        X = X + 1
        if produto["codigo"] == codigo:
            X = X - 1
            break
    if produtos[X] is not None and produto["vendidas"] == 0:
        conf = input(f"quer mesmo deletar produto de codigo '{codigo}', digite 1 para sim outras respostas serão não: ")
        if conf == '1':
            del produtos[X]
            print(f"Produto de codigo '{codigo}' deletado com sucesso!")
    else:
        print(f"Produto de codigo '{codigo}' Invalido por ter vendas or não existir!")

def listar_produtos():
    """Exibe todos os produtos cadastrados."""
    print("\n--- LISTA DE PRODUTOS ---")
    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        return

    for produto in produtos:
        print(LINHA)
        print(f"Código: {produto['codigo']}")
        print(f"Nome: {produto['nome']}")
        print(f"Categoria: {produto['categoria']}")
        print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
        print(f"Quantidade disponível: {produto['quantidade']}")
        print(f"Quantidade mínima: {produto['minimo']}")
        print(f"Situação: {verificar_estoque(produto)}")
    print(LINHA)


def consultar_produto():
    """Consulta as informações de um produto pelo código."""
    codigo = ler_texto_obrigatorio("Informe o código do produto: ", "o código")
    produto = buscar_produto(codigo)

    if produto is None:
        print("Produto não encontrado.")
        return

    print(LINHA)
    print("CONSULTA DE PRODUTO")
    print(LINHA)
    print(f"Código: {produto['codigo']}")
    print(f"Produto: {produto['nome']}")
    print(f"Categoria: {produto['categoria']}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Quantidade atual: {produto['quantidade']}")
    print(f"Estoque mínimo: {produto['minimo']}")
    print(f"Situação: {verificar_estoque(produto).upper()}")
    print(f"Unidades vendidas: {produto['vendidas']}")
    print(f"Faturamento do produto: {produto['faturamento']}")
    print(LINHA)


def registrar_entrada():
    """Registra a entrada de mercadorias no estoque."""
    print("\n--- ENTRADA NO ESTOQUE ---")
    codigo = ler_texto_obrigatorio("Código do produto: ", "o código")
    produto = buscar_produto(codigo)

    if produto is None:
        print("Erro: produto não encontrado no cadastro.")
        return

    adicionada = ler_inteiro("Quantidade a adicionar: ", 1)

    anterior = produto["quantidade"]
    produto["quantidade"] = anterior + adicionada

    print(f"Produto: {produto['nome']}")
    print(f"Quantidade anterior: {anterior}")
    print(f"Quantidade adicionada: {adicionada}")
    print(f"Novo saldo disponível: {produto['quantidade']}")


def registrar_venda():
    """Processa a venda de um único produto."""
    print("\n--- REGISTRO DE VENDA ---")
    codigo = ler_texto_obrigatorio("Código do produto: ", "o código")
    produto = buscar_produto(codigo)

    if produto is None:
        print("Erro: produto não encontrado.")
        return

    if produto["quantidade"] == 0:
        print("Erro: produto sem estoque disponível.")
        return

    quantidade = ler_inteiro("Quantidade a vender: ", 1)

    if quantidade > produto["quantidade"]:
        print(f"Erro: estoque insuficiente. Disponível: {produto['quantidade']}.")
        return

    valor_total = produto["preco"] * quantidade
    if valor_total > estatisticas["vendaMA"]:
        estatisticas["vendaMA"] = valor_total
    if valor_total < estatisticas["vendaME"]:
        estatisticas["vendaME"] = valor_total

    global primeiro
    if primeiro == True:
        estatisticas["vendaME"] = valor_total
        primeiro = False

    # Atualiza estoque e indicadores
    produto["quantidade"] -= quantidade
    produto["vendidas"] += quantidade
    produto["faturamento"] += valor_total
    estatisticas["faturamento"] += valor_total
    estatisticas["unidades_vendidas"] += quantidade

    lista = gerar_ranking()
    popular["quantMA"] = lista[0]
    popular["codigoMA"] = produto["codigo"]
    popular["quantME"] = lista[-1]
    popular["codigoME"] = produto["codigo"]

    estatisticas["total_vendas"] += 1

    periodo = ler_texto_obrigatorio("periodo que a venda foi realizada: ", "periodo invalido")

    while True:
        if periodo.lower() == "manha":
            vendasPeriodos[produto["matrizID"]][0] += quantidade
            break
        elif periodo.lower() == "tarde":
            vendasPeriodos[produto["matrizID"]][1] += quantidade
            break
        elif periodo.lower() == "noite":
            vendasPeriodos[produto["matrizID"]][2] += quantidade
            break
        elif periodo.lower() == "madrugada":
            vendasPeriodos[produto["matrizID"]][3] += quantidade
            break
        else:
            periodo = ler_texto_obrigatorio("periodo que a venda foi realizada é invalido : ", "periodo invalido Denovo")

    print(LINHA)
    print("VENDA REALIZADA")
    print(LINHA)
    print(f"Produto: {produto['nome']}")
    print(f"Quantidade: {quantidade}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Valor total: {formatar_moeda(valor_total)}")
    print(f"Estoque restante: {produto['quantidade']}")
    print(LINHA)


def contar_produtos_em_alerta():
    """Conta os produtos com quantidade atual menor ou igual ao mínimo."""
    contador = 0
    for produto in produtos:
        if produto["quantidade"] <= produto["minimo"]:
            contador += 1
    return contador


def listar_estoque_baixo():
    """Exibe os produtos em situação de alerta (inclui sem estoque)."""
    print("\n--- PRODUTOS COM ESTOQUE BAIXO ---")
    encontrou = False

    for produto in produtos:
        if produto["quantidade"] <= produto["minimo"]:
            if not encontrou:
                print(LINHA)
            encontrou = True
            print(f"Código: {produto['codigo']}")
            print(f"Produto: {produto['nome']}")
            print(f"Quantidade atual: {produto['quantidade']}")
            print(f"Quantidade mínima: {produto['minimo']}")
            if produto["quantidade"] == 0:
                print("Situação: SEM ESTOQUE")
            print(LINHA)

    if not encontrou:
        print("Não existem produtos em situação de alerta.")


def resumo_vendas():
    """Apresenta os indicadores comerciais."""
    total_vendas = estatisticas["total_vendas"]
    faturamento = estatisticas["faturamento"]

    print(LINHA)
    print("RESUMO GERAL DE VENDAS")
    print(LINHA)
    print(f"Total de produtos: {len(produtos)}")
    print(f"Total de vendas: {total_vendas}")
    print(f"Unidades vendidas: {estatisticas['unidades_vendidas']}")
    print(f"Faturamento: {formatar_moeda(faturamento)}")

    if total_vendas == 0:
        print("Ticket médio: nenhuma venda realizada até o momento.")
    else:
        ticket_medio = faturamento / total_vendas
        print(f"Ticket médio: {formatar_moeda(ticket_medio)}")

    print(f"Produtos em alerta: {contar_produtos_em_alerta()}")
    print(LINHA)

def Analise_estatística():
    """realiza a analise estatistica"""
    total_vendas = estatisticas["total_vendas"]
    faturamento = estatisticas["faturamento"]

    if total_vendas == 0:
        print("Ticket médio: nenhuma venda realizada até o momento.")
    else:
        ticket_medio = faturamento / total_vendas
        print(f"Ticket médio: {formatar_moeda(ticket_medio)}")
    produto = buscar_produto(popular["codigoMA"])
    if produto is not None:
        print("Produto mais vendido: ", produto["nome"])
    else:
        print("Produto mais vendido: Não existe")

    produto = buscar_produto(popular["codigoME"])
    if produto is not None:
        print("Produto menos vendido: ", produto["nome"])
    else:
        print("Produto menos vendido: Não existe")
    print("Maior venda  : ", estatisticas["vendaMA"])
    print("Menor venda  : ", estatisticas["vendaME"])

    soma = 0
    for produto in produtos:
        soma = produto['preco'] * produto["quantidade"] + soma

    print("Valor do estoque : ", formatar_moeda(soma))

def vem_antes_no_ranking(a, b):
    """Diz se o produto 'a' deve ficar à frente do produto 'b' no ranking."""
    if a["vendidas"] != b["vendidas"]:
        return a["vendidas"] > b["vendidas"]
    return a["nome"].lower() < b["nome"].lower()


def gerar_ranking():
    """Monta o ranking dos produtos vendidos"""
    lista = []
    for produto in produtos:
        if produto["vendidas"] > 0:
            lista.append(produto)

    for i in range(len(lista)):
        melhor = i
        for j in range(i + 1, len(lista)):
            if vem_antes_no_ranking(lista[j], lista[melhor]):
                melhor = j
        # i vira melhor e melhor vira i
        lista[i], lista[melhor] = lista[melhor], lista[i]
    return lista


def ranking():
    """Exibe o ranking de produtos mais vendidos."""
    print("\n--- RANKING DE PRODUTOS MAIS VENDIDOS ---")
    lista = gerar_ranking()

    if len(lista) == 0:
        print("Nenhum produto com vendas registradas.")
        return

    cabecalho = ["Pos.", "Código", "Produto", "Categoria", "Unidades", "Faturamento"]
    larguras = [4, 8, 18, 12, 8, 14]
    alinhamentos = [">", "<", "<", "<", ">", ">"]  # < esquerda, > direita
    separador = "+" + "+".join("-" * (l + 2) for l in larguras) + "+"

    def montar_linha(celulas):
        """Formata uma linha da tabela respeitando larguras e alinhamentos."""
        partes = []
        for i, celula in enumerate(celulas):
            texto = str(celula)[:larguras[i]]
            partes.append(f" {texto:{alinhamentos[i]}{larguras[i]}} ")
        return "|" + "|".join(partes) + "|"

    print(separador)
    print(montar_linha(cabecalho))
    print(separador)

    posicao = 1
    for produto in lista:
        print(montar_linha([
            posicao,
            produto["codigo"],
            produto["nome"],
            produto["categoria"],
            produto["vendidas"],
            formatar_moeda(produto["faturamento"]),
        ]))
        posicao += 1
    print(separador)

def busca_recursiva(codigo, indice=0):
    """acha e imprime detalhes de um codigo achado recursivamente"""
    if indice >= len(produtos):
        return None

    print("indice: ",indice)
    if produtos[indice]["codigo"] == codigo:

        print(LINHA)
        print("CONSULTA DE PRODUTO")
        print(LINHA)
        print(f"Código: {produtos[indice]['codigo']}")
        print(f"Produto: {produtos[indice]['nome']}")
        print(f"Categoria: {produtos[indice]['categoria']}")
        print(f"Preço unitário: {formatar_moeda(produtos[indice]['preco'])}")
        print(f"Quantidade atual: {produtos[indice]['quantidade']}")
        print(f"Estoque mínimo: {produtos[indice]['minimo']}")
        print(f"Situação: {verificar_estoque(produtos[indice]).upper()}")
        print(f"Unidades vendidas: {produtos[indice]['vendidas']}")
        print(f"Faturamento do produto: {produtos[indice]['faturamento']}")
        print(LINHA)

        return None

    return busca_recursiva(codigo,indice+1)

def estoque_recursivo(valor_total,indice=0):
    """conta o valor do estoque recursivamente"""
    if indice >= len(produtos):
        return valor_total
    valor_total = produtos[indice]["preco"] * produtos[indice]["quantidade"] + valor_total
    return estoque_recursivo(valor_total, indice+1)

def contar_categorias():
    """Conta quantas categorias diferentes existem entre os produtos."""
    categorias_vistas = []
    for produto in produtos:
        chave = produto["categoria"].strip().lower()
        if chave not in categorias_vistas:
            categorias_vistas.append(chave)
    return len(categorias_vistas)


def produto_maior_faturamento():
    """Retorna o produto com maior faturamento acumulado."""
    melhor = None
    for produto in produtos:
        if produto["faturamento"] <= 0:
            continue
        if melhor is None:
            melhor = produto
        elif produto["faturamento"] > melhor["faturamento"]:
            melhor = produto
        #elif (produto["faturamento"] == melhor["faturamento"] and produto["nome"].lower() < melhor["nome"].lower()):
            #melhor = produto
    return melhor


def categoria_maior_faturamento():
    """Retorna a categoria que mais faturou."""
    totais = {}
    for produto in produtos:
        chave = produto["categoria"].strip().lower()
        if chave not in totais:
            totais[chave] = [produto["categoria"].strip(), 0.0]
            totais[chave][1] += produto["faturamento"]

    melhor_chave = None
    for chave in totais:
        if totais[chave][1] <= 0:
            continue
        if melhor_chave is None:
            melhor_chave = chave
        elif totais[chave][1] > totais[melhor_chave][1]:
            melhor_chave = chave
        elif totais[chave][1] == totais[melhor_chave][1] and chave < melhor_chave:
            melhor_chave = chave

    if melhor_chave is None:
        return None
    return (totais[melhor_chave][0], totais[melhor_chave][1])


def periodo_mais_vendas():
    """Retorna o período com mais unidades vendidas."""
    nomes_periodos = ["Manhã", "Tarde", "Noite", "Madrugada"]
    totais = [0, 0, 0, 0]
    for produto in produtos:
        linha = vendasPeriodos[produto["matrizID"]]
        for j in range(4):
            totais[j] += linha[j]

    melhor = 0
    for j in range(1, 4):
        if totais[j] > totais[melhor]:
            melhor = j

    if totais[melhor] == 0:
        return None
    return (nomes_periodos[melhor], totais[melhor])


def relatorio_consolidado():
    """gera o relatório consolidado."""
    qtd_produtos = len(produtos)
    qtd_categorias = contar_categorias()

    unidades_disponiveis = 0
    for produto in produtos:
        unidades_disponiveis += produto["quantidade"]

    unidades_vendidas = estatisticas["unidades_vendidas"]
    operacoes = estatisticas["total_vendas"]
    faturamento = estatisticas["faturamento"]

    if operacoes == 0:
        ticket_medio = 0.0
    else:
        ticket_medio = faturamento / operacoes

    valor_estoque = estoque_recursivo(0)

    ranking_lista = gerar_ranking()  # já vem ordenado (empate: nome alfabético)
    if len(ranking_lista) > 0:
        mais_vendido = f"{ranking_lista[0]['nome']} ({ranking_lista[0]['vendidas']} un.)"
    else:
        mais_vendido = "Nenhuma venda registrada"

    prod_fat = produto_maior_faturamento()
    if prod_fat is not None:
        maior_fat_produto = f"{prod_fat['nome']} ({formatar_moeda(prod_fat['faturamento'])})"
    else:
        maior_fat_produto = "Nenhuma venda registrada"

    cat_fat = categoria_maior_faturamento()
    if cat_fat is not None:
        maior_fat_categoria = f"{cat_fat[0]} ({formatar_moeda(cat_fat[1])})"
    else:
        maior_fat_categoria = "Nenhuma venda registrada"

    periodo = periodo_mais_vendas()
    if periodo is not None:
        melhor_periodo = f"{periodo[0]} ({periodo[1]} un.)"
    else:
        melhor_periodo = "Nenhuma venda registrada"

    print(LINHA)
    print("RELATÓRIO GERENCIAL CONSOLIDADO")
    print(LINHA)
    print(f"Produtos cadastrados: {qtd_produtos}")
    print(f"Categorias existentes: {qtd_categorias}")
    print(f"Unidades disponíveis: {unidades_disponiveis}")
    print(f"Unidades vendidas: {unidades_vendidas}")
    print(f"Operações de venda: {operacoes}")
    print(f"Faturamento acumulado: {formatar_moeda(faturamento)}")
    print(f"Ticket médio: {formatar_moeda(ticket_medio)}")
    print(f"Valor estimado do estoque: {formatar_moeda(valor_estoque)}")
    print(f"Produto mais vendido: {mais_vendido}")
    print(f"Produto com maior faturamento: {maior_fat_produto}")
    print(f"Categoria com maior faturamento: {maior_fat_categoria}")
    print(f"Produtos com estoque baixo: {contar_produtos_em_alerta()}")
    print(f"Período com mais vendas: {melhor_periodo}")
    print(LINHA)

# ----------------------------------------------------------------------
# Programa principal
# ----------------------------------------------------------------------
def main():
    opcao = ""
    while opcao != "0":
        exibir_menu()
        opcao = input("Informe a opção desejada: ").strip()

        match opcao:
            case "1":
                cadastrar_produto()
            case "2":
                listar_produtos()
            case "3":
                consultar_produto()
            case "4":
                registrar_entrada()
            case "5":
                registrar_venda()
            case "6":
                listar_estoque_baixo()
            case "7":
                resumo_vendas()
            case "8":
                alterar_cadastro()
            case "9":
                del_cadastro()
            case "10":
                exibir_matriz_periodo()
            case "11":
                Analise_estatística()
            case "12":
                ranking()
            case "13":
                codigo = ler_texto_obrigatorio("digite o codigo a ser buscado recursivamente: ", "o codigo")
                busca_recursiva(codigo,0)
            case "14":
                print("Valor do estoque: ", formatar_moeda(estoque_recursivo(0,0)))
            case "15":
                relatorio_consolidado()
            case "0":
                print("Encerrando o StockPy. Até logo!")
            case _:
                print("Opção inválida! Escolha uma opção do menu.")


if __name__ == "__main__":
    main()