# -*- coding: utf-8 -*-
"""
caminhos.py
===========
Pastas que mudam de uma máquina para outra. Cada usuário define as suas no arquivo .env desta pasta
(o .env não vai para o GitHub; o modelo é o .env.example). Os notebooks importam daqui as raízes e
montam o resto do caminho, que é igual para todo mundo.

Variáveis do .env
-----------------
    PASTA_DRIVE_GUARDIAN  pasta "X. GAME11" do Google Drive da Guardian
    PASTA_REPO_PASSIVO    pasta onde este repositório foi clonado (a mesma em que está este arquivo)
    PASTA_FONTES          pasta com as fontes "Avenir Next LT Pro Regular.otf" e "Geometos Rounded.ttf"

Se alguma faltar, apontar para uma pasta que não existe ou a pasta do repositório não for esta,
a importação para com uma mensagem dizendo o que ajustar.

Uso
---
    from caminhos import DRIVE, RESEARCH, RAIZ_PASSIVO, REPO, FONTES
    suporte_codigo = os.path.join(RAIZ_PASSIVO, "4. ARQUIVOS_SUPORTE_CÓDIGO")

Para conferir a configuração da máquina:  python caminhos.py
"""
import os
import re

_AQUI = os.path.dirname(os.path.abspath(__file__))
_ENV = os.path.join(_AQUI, ".env")


def _ler_env(caminho):
    """Lê do .env só as variáveis PASTA_*, como texto puro.

    Não usa o python-dotenv de propósito: entre aspas duplas ele interpreta a barra invertida
    (\\r, \\t, \\n, \\a...) e estraga caminhos do Windows como "C:\\Users\\rafael\\tabelas".
    Aqui o valor vale exatamente como foi escrito, com ou sem aspas. Fora de aspas, " #" começa um comentário.
    """
    if not os.path.isfile(caminho):
        return {}
    with open(caminho, "rb") as f:
        bruto = f.read()
    try:
        if bruto[:2] in (b"\xff\xfe", b"\xfe\xff") or b"\x00" in bruto:
            raise UnicodeError("UTF-16")
        texto = bruto.decode("utf-8-sig")   # aceita UTF-8 com ou sem BOM
    except UnicodeError:
        raise RuntimeError(
            f"O arquivo .env ({caminho}) não está salvo em UTF-8, por isso não consigo ler.\n"
            "Abra o .env no VS Code ou no Bloco de Notas e salve com a codificação UTF-8.\n"
            'Isso costuma acontecer quando o arquivo é criado com ">" no PowerShell (UTF-16) ou salvo como ANSI.'
        ) from None

    valores = {}
    for linha in texto.splitlines():
        m = re.match(r"\s*(?:export\s+)?(PASTA_\w+)\s*=(.*)$", linha)
        if not m:
            continue
        valor = m.group(2).strip()
        entre_aspas = re.match(r"""(["'])(.*?)\1(?:\s+#.*)?$""", valor)
        if entre_aspas:
            valor = entre_aspas.group(2)
        else:
            valor = re.split(r"\s+#", valor, maxsplit=1)[0]
        valores[m.group(1)] = valor.strip()
    return valores


# Vale o que está escrito no .env, e não o que o kernel carregou quando abriu. Depois de um erro daqui,
# basta corrigir o .env e rodar a célula de novo; se a importação já tinha funcionado, as pastas ficam
# guardadas até reiniciar o kernel. Só as variáveis PASTA_* são lidas aqui; as demais seguem com cada notebook.
_DO_ENV = _ler_env(_ENV)

ARQUIVOS_FONTES = ("Avenir Next LT Pro Regular.otf", "Geometos Rounded.ttf")

# variável -> (o que é, exemplo de valor)
_VARIAVEIS = {
    "PASTA_DRIVE_GUARDIAN": ('a pasta "X. GAME11" do Google Drive da Guardian',
                             r"G:\.shortcut-targets-by-id\<id da pasta>\X. GAME11"),
    "PASTA_REPO_PASSIVO": ("a pasta onde este repositório foi clonado", _AQUI),
    "PASTA_FONTES": ("a pasta com as fontes " + " e ".join(f'"{f}"' for f in ARQUIVOS_FONTES),
                     os.path.join(os.path.expanduser("~"), "AppData", "Local", "Microsoft", "Windows", "Fonts")),
}


def _mesma_pasta(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def _ler_pastas():
    """Lê as variáveis do .env e devolve ({variável: pasta}, [problemas encontrados])."""
    pastas, problemas = {}, []
    for variavel, (descricao, exemplo) in _VARIAVEIS.items():
        valor = (_DO_ENV.get(variavel) or os.getenv(variavel) or "").strip().strip('"').strip("'").strip()
        if not valor:
            problemas.append(f"{variavel} não está definida. É {descricao}. Ex.: {variavel}={exemplo}")
            continue
        valor = os.path.normpath(valor)
        if not os.path.isdir(valor):
            problemas.append(f"{variavel} aponta para uma pasta que não existe: {valor}\n"
                             f"      É {descricao}. Ex.: {variavel}={exemplo}")
            continue
        pastas[variavel] = valor

    repo = pastas.get("PASTA_REPO_PASSIVO")
    if repo and not _mesma_pasta(repo, _AQUI):
        problemas.append(f"PASTA_REPO_PASSIVO aponta para {repo}, mas o código está rodando de {_AQUI}.\n"
                         f"      Ajuste para: PASTA_REPO_PASSIVO={_AQUI}")

    fontes = pastas.get("PASTA_FONTES")
    if fontes:
        faltando = [f for f in ARQUIVOS_FONTES if not os.path.isfile(os.path.join(fontes, f))]
        if faltando:
            problemas.append(f"PASTA_FONTES ({fontes}) não tem a(s) fonte(s): {', '.join(faltando)}")

    drive = pastas.get("PASTA_DRIVE_GUARDIAN")
    if drive and not os.path.isdir(os.path.join(drive, *_SUBPASTA_RESEARCH)):
        problemas.append(f"PASTA_DRIVE_GUARDIAN ({drive}) não tem a subpasta {os.path.join(*_SUBPASTA_RESEARCH)}.\n"
                         f'      Ela deve apontar para a pasta "X. GAME11" do Drive.')
    return pastas, problemas


_SUBPASTA_RESEARCH = ("GUARDIAN Institucional", "5. Planejamento & Processos", "2. 2023", "4. Research")

_pastas, _problemas = _ler_pastas()
if _problemas:
    raise RuntimeError(
        f"Configuração de pastas incompleta no .env ({_ENV}):\n"
        + "\n".join(f"  - {p}" for p in _problemas)
        + "\nCopie o .env.example para .env (se ainda não existir), preencha as variáveis PASTA_* e rode de novo."
    )

# ---------------------------------------------------------------- raízes de cada máquina (vêm do .env)
DRIVE = _pastas["PASTA_DRIVE_GUARDIAN"]
REPO = _pastas["PASTA_REPO_PASSIVO"]
FONTES = _pastas["PASTA_FONTES"]

# ---------------------------------------------------------------- pastas do Drive iguais para todos
RESEARCH = os.path.join(DRIVE, *_SUBPASTA_RESEARCH)
RAIZ_PASSIVO = os.path.join(RESEARCH, "Inteligência Passivos Guardian")


if __name__ == "__main__":
    print("Configuração de pastas OK:")
    for nome in ("DRIVE", "REPO", "FONTES", "RESEARCH", "RAIZ_PASSIVO"):
        print(f"  {nome:13s} {globals()[nome]}")
