# -*- coding: utf-8 -*-
import json
import os

class GerenciadorTabelas:
    """
    Classe responsável por carregar e fornecer os dados estruturados das tabelas normativas.
    Carrega os arquivos JSON para a memória apenas uma vez (Singleton) para garantir alta performance.
    """
    _dados = None
    
    # Monta o caminho absoluto para a pasta 'dados'
    _diretorio_atual = os.path.dirname(os.path.abspath(__file__))
    _diretorio_dados = os.path.join(_diretorio_atual, '..', 'dados')

    @classmethod
    def _carregar_se_necessario(cls):
        """Varre a pasta de dados e carrega todos os JSONs para a memória na primeira execução."""
        if cls._dados is None:
            cls._dados = {}
            
            # Verifica se a pasta existe para evitar erros
            if not os.path.exists(cls._diretorio_dados):
                print(f"Alerta: Diretório de dados não encontrado em {cls._diretorio_dados}")
                return
            
            # Lê todos os arquivos .json da pasta automaticamente
            for arquivo in os.listdir(cls._diretorio_dados):
                if arquivo.endswith('.json'):
                    chave = arquivo.replace('.json', '')
                    caminho_completo = os.path.join(cls._diretorio_dados, arquivo)
                    
                    try:
                        with open(caminho_completo, 'r', encoding='utf-8') as f:
                            cls._dados[chave] = json.load(f)
                    except Exception as e:
                        print(f"Erro ao carregar o arquivo {arquivo}: {e}")

    @classmethod
    def obter_tabela(cls, nome_tabela):
        """
        Retorna a lista completa de uma tabela específica.
        Ex: obter_tabela('manning') ou obter_tabela('taludes')
        """
        cls._carregar_se_necessario()
        return cls._dados.get(nome_tabela, [])

    @classmethod
    def obter_nomes_materiais_manning(cls):
        """
        Retorna apenas uma lista com os nomes dos materiais para preencher o Dropdown (Combobox).
        """
        cls._carregar_se_necessario()
        manning_data = cls._dados.get("manning", [])
        return [item.get("material", "") for item in manning_data if "material" in item]

    @classmethod
    def obter_detalhes_manning(cls, nome_material):
        """
        Busca e retorna o dicionário completo de um material específico na tabela de Manning.
        """
        cls._carregar_se_necessario()
        for item in cls._dados.get("manning", []):
            if item.get("material") == nome_material:
                return item
        return None