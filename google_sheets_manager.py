#!/usr/bin/env python3
"""
Módulo para gerenciar integração com Google Sheets
Lê respostas do Google Forms e detecta novas entradas
"""

import logging
from typing import List, Dict, Optional
from datetime import datetime
import os

logger = logging.getLogger(__name__)

class GoogleSheetsManager:
    """Gerencia a integração com Google Sheets"""
    
    def __init__(self, sheet_id: str, credentials_json: Optional[str] = None):
        """
        Inicializa o gerenciador de Google Sheets
        
        Args:
            sheet_id: ID da planilha do Google Sheets
            credentials_json: Caminho para arquivo JSON com credenciais do Google
        """
        self.sheet_id = sheet_id
        self.credentials_json = credentials_json
        self.service = None
        self.last_row_processed = 0
        
        if sheet_id:
            self._initialize_service()
    
    def _initialize_service(self):
        """Inicializa o serviço do Google Sheets API"""
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.service_account import Credentials
            from google.api_python_client import build
            
            if self.credentials_json and os.path.exists(self.credentials_json):
                credentials = Credentials.from_service_account_file(
                    self.credentials_json,
                    scopes=['https://www.googleapis.com/auth/spreadsheets.readonly']
                )
                self.service = build('sheets', 'v4', credentials=credentials)
                logger.info("✅ Conectado ao Google Sheets com sucesso!")
            else:
                logger.warning("⚠️ Arquivo de credenciais não encontrado. Modo offline.")
        except Exception as e:
            logger.error(f"❌ Erro ao conectar ao Google Sheets: {e}")
    
    def get_new_responses(self) -> List[Dict]:
        """
        Obtém novas respostas do Google Forms
        
        Returns:
            Lista de dicionários com as novas respostas
        """
        if not self.service or not self.sheet_id:
            logger.warning("⚠️ Google Sheets não configurado. Retornando dados de exemplo.")
            return self._get_example_responses()
        
        try:
            # Lê todas as linhas da planilha
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.sheet_id,
                range='Form Responses 1'
            ).execute()
            
            values = result.get('values', [])
            
            if not values:
                logger.info("Nenhuma resposta encontrada na planilha.")
                return []
            
            # Primeira linha é o cabeçalho
            headers = values[0] if values else []
            responses = []
            
            # Processa apenas novas linhas
            for idx, row in enumerate(values[1:], start=1):
                if idx > self.last_row_processed:
                    response_dict = {}
                    for header_idx, header in enumerate(headers):
                        response_dict[header] = row[header_idx] if header_idx < len(row) else ""
                    
                    response_dict['row_number'] = idx
                    response_dict['timestamp'] = datetime.now().isoformat()
                    responses.append(response_dict)
            
            self.last_row_processed = len(values) - 1
            
            if responses:
                logger.info(f"✅ {len(responses)} nova(s) resposta(s) encontrada(s)!")
            
            return responses
        
        except Exception as e:
            logger.error(f"❌ Erro ao ler Google Sheets: {e}")
            return []
    
    def _get_example_responses(self) -> List[Dict]:
        """
        Retorna respostas de exemplo para teste
        
        Returns:
            Lista de respostas de exemplo
        """
        return [
            {
                'timestamp': datetime.now().isoformat(),
                'Nome': 'João Silva',
                'Email': 'joao@example.com',
                'Telefone': '(11) 98765-4321',
                'Experiência em Camping': 'Sim, tenho experiência',
                'Disponibilidade': 'Fins de semana',
                'row_number': 1
            },
            {
                'timestamp': datetime.now().isoformat(),
                'Nome': 'Maria Santos',
                'Email': 'maria@example.com',
                'Telefone': '(11) 99876-5432',
                'Experiência em Camping': 'Não, primeira vez',
                'Disponibilidade': 'Terças e quintas',
                'row_number': 2
            }
        ]
    
    def format_response_for_display(self, response: Dict) -> str:
        """
        Formata uma resposta para exibição
        
        Args:
            response: Dicionário com a resposta
        
        Returns:
            String formatada para exibição
        """
        formatted = "📋 **Informações do Sevaka:**\n\n"
        
        for key, value in response.items():
            if key not in ['row_number', 'timestamp']:
                formatted += f"**{key}:** {value}\n"
        
        return formatted
    
    def is_approved(self, response: Dict) -> Optional[bool]:
        """
        Verifica se um Sevaka foi aprovado
        (Será implementado com lógica customizada)
        
        Args:
            response: Dicionário com a resposta
        
        Returns:
            True se aprovado, False se não, None se indeterminado
        """
        # Por enquanto, retorna None (decisão manual)
        # Pode ser expandido com lógica automática
        return None

# Exemplo de uso
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    manager = GoogleSheetsManager(sheet_id="")
    responses = manager.get_new_responses()
    
    for response in responses:
        print(manager.format_response_for_display(response))
        print("\n" + "="*50 + "\n")
