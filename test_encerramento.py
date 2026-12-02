"""Testes de encerramento e persistência, usando arquivos temporários."""
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class TestEncerramento(unittest.TestCase):
    def executar(self, entrada):
        with tempfile.TemporaryDirectory() as diretorio:
            pasta = Path(diretorio)
            origem = Path(__file__).resolve().parent
            for arquivo in origem.glob('*.py'):
                shutil.copy2(arquivo, pasta / arquivo.name)
            ambiente = dict(os.environ, PYTHONIOENCODING='utf-8')
            resultado = subprocess.run(
                [sys.executable, str(pasta / 'main.py')], input=entrada,
                text=True, encoding='utf-8', capture_output=True, env=ambiente,
                timeout=15,
            )
            with (pasta / 'dados' / 'planos.csv').open(encoding='utf-8', newline='') as f:
                planos = list(csv.DictReader(f))
            return resultado, planos

    def test_fim_entrada_no_submenu_preserva_cadastro_concluido(self):
        resultado, planos = self.executar('2\n1\nPlano Teste\n99\n1\n')
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn('Entrada encerrada', resultado.stdout)
        self.assertEqual([p['nome'] for p in planos], ['Plano Teste'])

    def test_fim_entrada_em_cadastro_incompleto_nao_apaga_anterior(self):
        resultado, planos = self.executar('2\n1\nPlano Teste\n99\n1\n1\nIncompleto\n')
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual([p['nome'] for p in planos], ['Plano Teste'])


if __name__ == '__main__':
    unittest.main()
