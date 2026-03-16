#!/usr/bin/env python3
"""
Módulo para gerar mensagens personalizadas com IA - Versão 2
Usa TODOS os campos do formulário para máxima personalização
"""

import logging
import os
from typing import Dict, Optional
from openai import OpenAI

logger = logging.getLogger(__name__)

class MessageGeneratorV2:
    """Gera mensagens personalizadas com IA usando todos os campos"""
    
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
        Gera uma mensagem de aprovação super personalizada
        
        Args:
            sevaka_data: Dicionário com todos os dados do Sevaka
        
        Returns:
            Mensagem personalizada de aprovação
        """
        if self.client:
            return self._generate_with_ai(sevaka_data, "approval")
        else:
            return self._generate_default_approval(sevaka_data)
    
    def generate_rejection_message(self, sevaka_data: Dict) -> str:
        """
        Gera uma mensagem de não aprovação super personalizada
        
        Args:
            sevaka_data: Dicionário com todos os dados do Sevaka
        
        Returns:
            Mensagem personalizada de não aprovação
        """
        if self.client:
            return self._generate_with_ai(sevaka_data, "rejection")
        else:
            return self._generate_default_rejection(sevaka_data)
    
    def _generate_with_ai(self, sevaka_data: Dict, message_type: str) -> str:
        """
        Gera mensagem usando IA com TODOS os campos
        
        Args:
            sevaka_data: Dados completos do Sevaka
            message_type: "approval" ou "rejection"
        
        Returns:
            Mensagem gerada pela IA
        """
        try:
            first_name = sevaka_data.get('First name', 'Querido Sevaka')
            last_name = sevaka_data.get('Last name', '')
            full_name = f"{first_name} {last_name}".strip()
            
            # Preparar contexto com todos os dados
            context = self._prepare_context(sevaka_data)
            
            if message_type == "approval":
                prompt = f"""
Você é um assistente compassivo e sábio do projeto Vedanta/Ashram.
Crie uma mensagem calorosa, acolhedora e MUITO PERSONALIZADA de APROVAÇÃO para um novo Sevaka.

DADOS COMPLETOS DO SEVAKA:
{context}

A mensagem deve:
- Ser informal, calorosa e genuína
- Mencionar detalhes específicos do Sevaka (habilidades, motivação, etc.)
- Reconhecer sua motivação para fazer Seva
- Ser inspirada na tradição Hindu-Védica e valores de Seva
- Mencionar que foi aprovado para participar
- Perguntar sobre disponibilidade e próximos passos
- Ter no máximo 4-5 parágrafos
- Terminar com uma pergunta engajadora ou convite

Responda apenas com a mensagem, sem explicações adicionais.
                """
            else:  # rejection
                prompt = f"""
Você é um assistente compassivo e sábio do projeto Vedanta/Ashram.
Crie uma mensagem respeitosa, compassiva e MUITO PERSONALIZADA de NÃO APROVAÇÃO para um novo Sevaka.

DADOS COMPLETOS DO SEVAKA:
{context}

A mensagem deve:
- Ser respeitosa, compassiva e genuína
- Reconhecer a motivação e habilidades do Sevaka
- Explicar gentilmente por que não foi aprovado desta vez
- Oferecer oportunidades futuras
- Ser inspirada na tradição Hindu-Védica e valores de Seva
- Deixar a porta aberta para futuras participações
- Encorajar o Sevaka a continuar sua jornada espiritual
- Ter no máximo 3-4 parágrafos

Responda apenas com a mensagem, sem explicações adicionais.
                """
            
            response = self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {"role": "system", "content": "Você é um assistente compassivo, sábio e amoroso do projeto Vedanta. Você entende profundamente os valores de Seva, Dharma e a tradição Hindu-Védica."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=800
            )
            
            message = response.choices[0].message.content.strip()
            logger.info(f"✅ Mensagem gerada com IA para {full_name}")
            return message
        
        except Exception as e:
            logger.error(f"❌ Erro ao gerar mensagem com IA: {e}")
            if message_type == "approval":
                return self._generate_default_approval(sevaka_data)
            else:
                return self._generate_default_rejection(sevaka_data)
    
    def _prepare_context(self, sevaka_data: Dict) -> str:
        """
        Prepara um contexto formatado com todos os dados
        
        Args:
            sevaka_data: Dados do Sevaka
        
        Returns:
            String com contexto formatado
        """
        context = ""
        
        # Dados pessoais
        if sevaka_data.get('First name'):
            context += f"Nome: {sevaka_data.get('First name')} {sevaka_data.get('Last name', '')}\n"
        if sevaka_data.get('Email'):
            context += f"Email: {sevaka_data.get('Email')}\n"
        if sevaka_data.get('Phone number'):
            context += f"Telefone: {sevaka_data.get('Phone number')}\n"
        if sevaka_data.get('Data de nascimento'):
            context += f"Data de nascimento: {sevaka_data.get('Data de nascimento')}\n"
        if sevaka_data.get('Sexo'):
            context += f"Sexo: {sevaka_data.get('Sexo')}\n"
        if sevaka_data.get('Cidade onde mora'):
            context += f"Cidade: {sevaka_data.get('Cidade onde mora')}\n"
        
        context += "\n"
        
        # Informações profissionais e educacionais
        if sevaka_data.get('Profissão'):
            context += f"Profissão: {sevaka_data.get('Profissão')}\n"
        if sevaka_data.get('Turma'):
            context += f"Turma: {sevaka_data.get('Turma')}\n"
        
        context += "\n"
        
        # Experiência anterior
        if sevaka_data.get('Você já participou de algum Vedanta Camp antes?'):
            context += f"Experiência anterior: {sevaka_data.get('Você já participou de algum Vedanta Camp antes?')}\n"
        
        context += "\n"
        
        # Motivação e habilidades
        if sevaka_data.get('Por que você gostaria de fazer Seva?'):
            context += f"Motivação para Seva: {sevaka_data.get('Por que você gostaria de fazer Seva?')}\n"
        if sevaka_data.get('Você tem alguma habilidade que acredite que possa ser útil dentro deste contexto do Ashram? Lembrando que não necessariamente você será colocado na tarefa que requeira esta habilidade.'):
            context += f"Tem habilidades úteis: {sevaka_data.get('Você tem alguma habilidade que acredite que possa ser útil dentro deste contexto do Ashram? Lembrando que não necessariamente você será colocado na tarefa que requeira esta habilidade.')}\n"
        if sevaka_data.get('Descreva, em poucas palavras, sua habilidade'):
            context += f"Descrição de habilidades: {sevaka_data.get('Descreva, em poucas palavras, sua habilidade')}\n"
        
        context += "\n"
        
        # Informações de saúde
        if sevaka_data.get('Você tem algum impedimento psicológico que o impeça de fazer algum tipo de Seva? Se sim, comente.'):
            context += f"Impedimentos psicológicos: {sevaka_data.get('Você tem algum impedimento psicológico que o impeça de fazer algum tipo de Seva? Se sim, comente.')}\n"
        if sevaka_data.get('Você tem algum impedimento físico que o impeça de fazer algum tipo de Seva? Se sim, comente.'):
            context += f"Impedimentos físicos: {sevaka_data.get('Você tem algum impedimento físico que o impeça de fazer algum tipo de Seva? Se sim, comente.')}\n"
        if sevaka_data.get('Você tem TDAH, dislexia ou autismo?'):
            context += f"TDAH/Dislexia/Autismo: {sevaka_data.get('Você tem TDAH, dislexia ou autismo?')}\n"
        
        context += "\n"
        
        # Informações adicionais
        if sevaka_data.get('Tem mais alguma informação que você considera importante a organização saber sobre você?'):
            context += f"Informações adicionais: {sevaka_data.get('Tem mais alguma informação que você considera importante a organização saber sobre você?')}\n"
        
        return context
    
    def _generate_default_approval(self, sevaka_data: Dict) -> str:
        """
        Gera mensagem padrão de aprovação (sem IA)
        
        Args:
            sevaka_data: Dados do Sevaka
        
        Returns:
            Mensagem padrão
        """
        first_name = sevaka_data.get('First name', 'Querido Sevaka')
        habilidades = sevaka_data.get('Descreva, em poucas palavras, sua habilidade', '')
        motivacao = sevaka_data.get('Por que você gostaria de fazer Seva?', '')
        
        message = f"""🙏 Bem-vindo ao Vedanta Camp!

Olá {first_name}!

Que alegria! Sua inscrição foi aprovada para o próximo Vedanta Camp! 

Reconhecemos sua dedicação e motivação para fazer Seva. {"Suas habilidades em " + habilidades + " serão muito valiosas!" if habilidades else "Sua presença e energia serão muito valiosas!"}

Você será parte de um grupo especial de Sevakas comprometidos com o serviço desinteressado e o crescimento espiritual. Juntos, criaremos um espaço sagrado de transformação e aprendizado.

Qual é sua disponibilidade para o próximo encontro? Estamos ansiosos para tê-lo conosco! 🌿"""
        
        return message
    
    def _generate_default_rejection(self, sevaka_data: Dict) -> str:
        """
        Gera mensagem padrão de não aprovação (sem IA)
        
        Args:
            sevaka_data: Dados do Sevaka
        
        Returns:
            Mensagem padrão
        """
        first_name = sevaka_data.get('First name', 'Querido Sevaka')
        
        message = f"""🙏 Obrigado pelo seu interesse!

Olá {first_name}!

Agradecemos profundamente seu interesse no Vedanta Camp e sua dedicação ao caminho do Seva.

Infelizmente, desta vez não conseguimos incluir sua inscrição no grupo atual. Isso não significa que você não seja bem-vindo! Continuaremos com encontros regulares, e você pode se inscrever novamente na próxima oportunidade.

O caminho espiritual é uma jornada contínua. Esperamos vê-lo em breve! Que você continue sua prática e crescimento espiritual. 🌿

Tem alguma dúvida? Estamos à disposição!"""
        
        return message

# Exemplo de uso
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    generator = MessageGeneratorV2()
    
    test_data = {
        'First name': 'João',
        'Last name': 'Silva',
        'Email': 'joao@example.com',
        'Phone number': '(11) 98765-4321',
        'Profissão': 'Engenheiro',
        'Você já participou de algum Vedanta Camp antes?': 'Não',
        'Por que você gostaria de fazer Seva?': 'Para servir e crescer espiritualmente',
        'Descreva, em poucas palavras, sua habilidade': 'Organização e liderança'
    }
    
    print("=== MENSAGEM DE APROVAÇÃO ===")
    print(generator.generate_approval_message(test_data))
    print("\n=== MENSAGEM DE REJEIÇÃO ===")
    print(generator.generate_rejection_message(test_data))
