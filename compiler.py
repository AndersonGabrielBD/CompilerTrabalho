from dataclasses import dataclass
from typing import List, Optional, Tuple, Dict
import sys


# ===========================
#  Fase 1: Análise Léxica
# ===========================

RESERVED_WORDS = {"SET", "ADD", "SUB", "MUL", "DIV", "PRINT"}


@dataclass
class Token:
    tipo: str   # "KEYWORD", "IDENTIFIER", "NUMBER"
    valor: str


class Lexer:


    def tokenize_line(self, linha: str, numero_linha: int) -> Optional[List[Token]]:
        linha = linha.strip()
        if not linha:
            return None  

        partes = linha.split()
        tokens: List[Token] = []

        for parte in partes:
            if parte in RESERVED_WORDS:
                tokens.append(Token("KEYWORD", parte))
            elif parte.isdigit():
                tokens.append(Token("NUMBER", parte))
            elif parte.isalpha():
                if parte in RESERVED_WORDS:
                    print(f"Erro léxico na linha {numero_linha}: uso inválido de palavra reservada '{parte}' como identificador.")
                    return None
                tokens.append(Token("IDENTIFIER", parte))
            else:
                print(f"Erro léxico na linha {numero_linha}: token inválido '{parte}'.")
                return None

        return tokens

    def tokenize(self, linhas: List[str]) -> List[Tuple[int, Optional[List[Token]]]]:
        resultado: List[Tuple[int, Optional[List[Token]]]] = []
        for numero_linha, linha in enumerate(linhas, start=1):
            tokens = self.tokenize_line(linha, numero_linha)
            resultado.append((numero_linha, tokens))
        return resultado




@dataclass
class ASTNode:
    tipo: str  # "SET", "ADD", "SUB", "MUL", "DIV", "PRINT"
    op1: Optional[Token] = None
    op2: Optional[Token] = None


class Parser:

    def parse_line(self, numero_linha: int, tokens: List[Token]) -> Optional[ASTNode]:
        if not tokens:
            return None

        comando = tokens[0]

        if comando.tipo != "KEYWORD":
            print(f"Erro sintático na linha {numero_linha}: comando inválido '{comando.valor}'.")
            return None

        # SET nome numero
        if comando.valor == "SET":
            if len(tokens) != 3:
                print(f"Erro sintático na linha {numero_linha}: estrutura esperada 'SET IDENTIFIER NUMBER'.")
                return None
            ident, numero = tokens[1], tokens[2]
            if ident.tipo != "IDENTIFIER" or numero.tipo != "NUMBER":
                print(f"Erro sintático na linha {numero_linha}: tipos inválidos em 'SET'.")
                return None
            return ASTNode("SET", op1=ident, op2=numero)

        # PRINT nome
        if comando.valor == "PRINT":
            if len(tokens) != 2:
                print(f"Erro sintático na linha {numero_linha}: estrutura esperada 'PRINT IDENTIFIER'.")
                return None
            ident = tokens[1]
            if ident.tipo != "IDENTIFIER":
                print(f"Erro sintático na linha {numero_linha}: PRINT aceita apenas identificadores.")
                return None
            return ASTNode("PRINT", op1=ident)

        # Operações aritméticas: ADD, SUB, MUL, DIV
        if comando.valor in {"ADD", "SUB", "MUL", "DIV"}:
            if len(tokens) != 3:
                print(f"Erro sintático na linha {numero_linha}: estrutura esperada '{comando.valor} OPERAND OPERAND'.")
                return None
            op1, op2 = tokens[1], tokens[2]

            if not self._operando_valido(op1) or not self._operando_valido(op2):
                print(f"Erro sintático na linha {numero_linha}: operandos inválidos em '{comando.valor}'.")
                return None

            return ASTNode(comando.valor, op1=op1, op2=op2)

        print(f"Erro sintático na linha {numero_linha}: comando desconhecido '{comando.valor}'.")
        return None

    @staticmethod
    def _operando_valido(token: Token) -> bool:
        return token.tipo in {"IDENTIFIER", "NUMBER"}

    def parse(self, linhas_tokenizadas: List[Tuple[int, Optional[List[Token]]]]) -> List[Tuple[int, ASTNode]]:
        ast: List[Tuple[int, ASTNode]] = []
        for numero_linha, tokens in linhas_tokenizadas:
            if tokens is None:
                continue  # já houve erro léxico
            nodo = self.parse_line(numero_linha, tokens)
            if nodo is not None:
                ast.append((numero_linha, nodo))
        return ast


# ===========================
#  Fase 3: Análise Semântica
# ===========================

class SemanticAnalyzer:
    """
    Responsável por verificar:
      - uso de variáveis não declaradas
      - regras semânticas da linguagem

    Utiliza uma tabela de símbolos (symbol_table) simples:
      - chave: nome da variável
      - valor: literal numérico atribuído (string)
    """

    def __init__(self) -> None:
        self.symbol_table: Dict[str, str] = {}

    def analyze(self, ast: List[Tuple[int, ASTNode]]) -> List[Tuple[int, ASTNode]]:
        instrucoes_validas: List[Tuple[int, ASTNode]] = []

        for numero_linha, nodo in ast:
            tipo = nodo.tipo

            if tipo == "SET":
                nome = nodo.op1.valor
                valor = nodo.op2.valor

                if nome in RESERVED_WORDS:
                    print(f"Erro semântico na linha {numero_linha}: nome de variável '{nome}' é palavra reservada.")
                    continue

                # registra/atualiza a variável na tabela de símbolos
                self.symbol_table[nome] = valor
                instrucoes_validas.append((numero_linha, nodo))

            elif tipo in {"ADD", "SUB", "MUL", "DIV"}:
                if not self._operando_semanticamente_valido(nodo.op1, numero_linha):
                    continue
                if not self._operando_semanticamente_valido(nodo.op2, numero_linha):
                    continue
                instrucoes_validas.append((numero_linha, nodo))

            elif tipo == "PRINT":
                nome = nodo.op1.valor
                if nome not in self.symbol_table:
                    print(f"Erro semântico na linha {numero_linha}: variável '{nome}' não declarada.")
                    continue
                instrucoes_validas.append((numero_linha, nodo))

        return instrucoes_validas

    def _operando_semanticamente_valido(self, token: Token, numero_linha: int) -> bool:
        if token.tipo == "NUMBER":
            return True
        if token.tipo == "IDENTIFIER":
            if token.valor not in self.symbol_table:
                print(f"Erro semântico na linha {numero_linha}: variável '{token.valor}' não declarada.")
                return False
            return True
        # não deveria chegar aqui se a análise sintática estiver correta
        print(f"Erro semântico na linha {numero_linha}: tipo de operando inválido.")
        return False



class CodeGenerator:


    OPERADOR_MAP = {
        "ADD": "+",
        "SUB": "-",
        "MUL": "*",
        "DIV": "/",
    }

    def generate(self, ast: List[Tuple[int, ASTNode]]) -> List[str]:
        linhas_python: List[str] = []

        for _, nodo in ast:
            if nodo.tipo == "SET":
                nome = nodo.op1.valor
                valor = nodo.op2.valor
                linhas_python.append(f"{nome} = {valor}")

            elif nodo.tipo in {"ADD", "SUB", "MUL", "DIV"}:
                op_simbolo = self.OPERADOR_MAP[nodo.tipo]
                esq = nodo.op1.valor
                dir_ = nodo.op2.valor
                linhas_python.append(f"print({esq} {op_simbolo} {dir_})")

            elif nodo.tipo == "PRINT":
                nome = nodo.op1.valor
                linhas_python.append(f"print({nome})")

        return linhas_python


# ===========================
#  Função principal do compilador
# ===========================

def compilar_calclang(caminho_entrada: str, caminho_saida: str) -> None:
    try:
        with open(caminho_entrada, "r") as f:
            linhas = f.readlines()
    except FileNotFoundError:
        print(f"Erro: arquivo de entrada '{caminho_entrada}' não encontrado.")
        return

    print("Iniciando compilação CalcLang 2.0...\n")

    lexer = Lexer()
    parser = Parser()
    semantic = SemanticAnalyzer()
    codegen = CodeGenerator()

    # 1) Análise léxica
    linhas_tokenizadas = lexer.tokenize(linhas)

    # 2) Análise sintática
    ast = parser.parse(linhas_tokenizadas)

    # 3) Análise semântica
    ast_valida = semantic.analyze(ast)

    # 4) Geração de código
    codigo_python = codegen.generate(ast_valida)

    if not codigo_python:
        print("\nNenhuma instrução válida para gerar código Python.")
        return

    with open(caminho_saida, "w") as f:
        f.write("\n".join(codigo_python) + "\n")

    print(f"\nCompilação concluída com sucesso.")
    print(f"Código Python gerado em: {caminho_saida}")


def gerar_arquivo_teste(caminho: str) -> None:
    """
    Gera um arquivo de teste de exemplo em CalcLang 2.0.
    """
    conteudo = """SET a 10
SET b 5
ADD a b
PRINT a

ADD c 10
PRINT c
"""

    with open(caminho, "w") as f:
        f.write(conteudo)

    print(f"Arquivo de teste criado em: {caminho}")


if __name__ == "__main__":
    # Uso esperado:
    #   python compiler.py entrada.calc saida.py
    #
    # Opcionalmente, se não forem passados argumentos, será gerado
    # um arquivo de teste 'entrada.calc' e compilado para 'saida.py'.

    if len(sys.argv) == 3:
        entrada = sys.argv[1]
        saida = sys.argv[2]
    else:
        entrada = "entrada.calc"
        saida = "saida.py"
        print("Nenhum arquivo informado na linha de comando.")
        print(f"Gerando arquivo de teste padrão '{entrada}'...\n")
        gerar_arquivo_teste(entrada)

    compilar_calclang(entrada, saida)
