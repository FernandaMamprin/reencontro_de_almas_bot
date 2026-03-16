#!/usr/bin/env python3
"""
Módulo para gerar mensagens personalizadas com IA
Usa OpenAI para criar diálogos naturais e personalizados
"""

import logging
import os
from typing import Dict, Optional
from openai import OpenAI

logger = logging.getLogger(__name__)

class MessageGenerator:
    """Gera mensagens personalizadas com IA"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Inicializa o gerador de mensagens
        
        Args:
            api_key: Chave da API OpenAI
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.client = None
        
        if self.api_key:
            try:
                self.client = OpenAI(api_key=self.api_key)
                logger.info("✅ OpenAI conectado com sucesso!")
            except Exception as e:
                logger.warning(f"⚠️ Erro ao conectar OpenAI: {e}")
    
    def generate_approval_message(self, sevaka_data: Dict) -> str:
        """
        Gera uma mensagem de aprovação personalizada
        
        Args:
            sevaka_data: Dicionário com dados do Sevaka
        
        Returns:
            Mensagem personalizada de aprovação
        """
        if self.client:
            return self._generate_with_ai(sevaka_data, "approval")
        else:
            return self._generate_default_approval(sevaka_data)
    
    def generate_rejection_message(self, sevaka_data: Dict) -> str:
        """
        Gera uma mensagem de não aprovação personalizada
        
        Args:
            sevaka_data: Dicionário com dados do Sevaka
        
        Returns:
            Mensagem personalizada de não aprovação
        """
        if self.client:
            return self._generate_with_ai(sevaka_data, "rejection")
        else:
            return self._generate_default_rejection(sevaka_data)
    
    def _generate_with_ai(self, sevaka_data: Dict, message_type: str) -> str:
        """
        Gera mensagem usando IA
        
        Args:
            sevaka_data: Dados do Sevaka
            message_type: "approval" ou "rejection"
        
        Returns:
            Mensagem gerada pela IA
        """
        try:
            sevaka_name = sevaka_data.get('Nome', 'Querido Sevaka')
            
            if message_type == "approval":
                prompt = f"""
Você é um assistente do projeto "Reencontro de Almas" em São Thomé das Letras.
Crie uma mensagem calorosa, acolhedora e personalizada de APROVAÇÃO para um novo Sevaka.

Nome do Sevaka: {sevaka_name}
Dados do Sevaka: {sevaka_data}

A mensagem deve:
- Ser informal e calorosa
- Mencionar o projeto Reencontro de Almas
- Mencionar o lote de incensos (730 unidades) para puja de 1 ano
- Mencionar o projeto Pequena Tribo (bolsa escolar)
- Ser inspirada na tradição Hindu-Védica
- Ter no máximo 3-4 parágrafos
- Terminar com uma pergunta engajadora

Responda apenas com a mensagem, sem explicações adicionais.
                """
            else:  # rejection
                prompt = f"""
Você é um assistente do projeto "Reencontro de Almas" em São Thomé das Letras.
Crie uma mensagem respeitosa, compassiva e personalizada de NÃO APROVAÇÃO para um novo Sevaka.

Nome do Sevaka: {sevaka_name}
Dados do Sevaka: {sevaka_data}

A mensagem deve:
- Ser respeitosa e compassiva
- Explicar gentilmente por que não foi aprovado desta vez
- Oferecer oportunidades futuras
- Ser inspirada na tradição Hindu-Védica
- Ter no máximo 2-3 parágrafos
- Deixar a porta aberta para futuras participações

Responda apenas com a mensagem, sem explicações adicionais.
                """
            
            response = self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {"role": "system", "content": "Você é um assistente compassivo e sábio do projeto Reencontro de Almas."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            message = response.choices[0].message.content.strip()
            logger.info(f"✅ Mensagem gerada com IA para {sevaka_name}")
            return message
        
        except Exception as e:
            logger.error(f"❌ Erro ao gerar mensagem com IA: {e}")
            if message_type == "approval":
                return self._generate_default_approval(sevaka_data)
            else:
                return self._generate_default_rejection(sevaka_data)
    
    def _generate_default_approval(self, sevaka_data: Dict) -> str:
        """
        Gera mensagem padrão de aprovação (sem IA)
        
        Args:
            sevaka_data: Dados do Sevaka
        
        Returns:
            Mensagem padrão
        """
        name = sevaka_data.get('Nome', 'Querido Sevaka')
        
        message = f"""🙏 Bem-vindo ao Reencontro de Almas!

Olá {name}!

Que alegria! Sua inscrição foi aprovada para o próximo Reencontro de Almas em São Thomé das Letras! 

Você fará parte de um grupo especial de 6-10 pessoas dedicadas à confecção de incensos 100% naturais. Cada lote de 730 unidades permite que você realize sua puja por 1 ano inteiro, enquanto mantém uma criança no contra-turno escolar através do projeto Pequena Tribo.

Estamos honrados em tê-lo conosco nesta jornada de transformação e serviço.

Qual é sua disponibilidade para o próximo encontro? 🌿"""
        
        return message
    
    def _generate_default_rejection(self, sevaka_data: Dict) -> str:
        """
        Gera mensagem padrão de não aprovação (sem IA)
        
        Args:
            sevaka_data: Dados do Sevaka
        
        Returns:
            Mensagem padrão
        """
        name = sevaka_data.get('Nome', 'Querido Sevaka')
        
        message = f"""🙏 Obrigado pelo seu interesse!

Olá {name}!

Agradecemos profundamente seu interesse no projeto Reencontro de Almas. Infelizmente, desta vez não conseguimos incluir sua inscrição no grupo atual.

Isso não significa que você não seja bem-vindo! Continuaremos com encontros mensais e quinzenais. Você pode se inscrever novamente na próxima oportunidade.

O projeto Reencontro de Almas é uma jornada contínua de transformação. Esperamos vê-lo em breve! 🌿

Tem alguma dúvida? Estamos à disposição!"""
        
        return message

# Exemplo de uso
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    generator = MessageGenerator()
    
    test_data = {
        'Nome': 'João Silva',
        'Email': 'joao@example.com',
        'Experiência em Camping': 'Sim'
    }
    
    print("=== MENSAGEM DE APROVAÇÃO ===")
    print(generator.generate_approval_message(test_data))
    print("\n=== MENSAGEM DE REJEIÇÃO ===")
    print(generator.generate_rejection_message(test_data))
