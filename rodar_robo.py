"""Roda o robo_envio_print.v2.ipynb fora do VS Code.

É o que a tarefa agendada do Windows "Guardian - Robo print GARE11" executa todo dia
às 10:05. O código continua sendo o do notebook: qualquer alteração feita lá vale aqui
no próximo início. Para parar o robô, feche a janela do console.
"""
import ctypes
import json
import os
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
NOTEBOOK = os.path.join(PASTA, "robo_envio_print.v2.ipynb")

# O console do Windows não é UTF-8 e os logs do robô têm emojis.
for saida in (sys.stdout, sys.stderr):
    saida.reconfigure(encoding="utf-8", errors="replace")
ctypes.windll.kernel32.SetConsoleTitleW("Robô print GARE11 — feche esta janela para parar")

os.chdir(PASTA)  # o .env e os caminhos relativos do notebook partem daqui
with open(NOTEBOOK, encoding="utf-8") as f:
    celulas = json.load(f)["cells"]
codigo = "\n\n".join("".join(c["source"]) for c in celulas if c["cell_type"] == "code")

exec(compile(codigo, NOTEBOOK, "exec"), {"__name__": "__main__", "__file__": NOTEBOOK})
