#!/usr/bin/env python3
"""
Módulo de lógica de aprovação para Seva
Define critérios e gera sugestões de aprovação/rejeição
"""

import logging
from typing import Dict, Tuple
from enum import Enum

logger = logging.getLogger(__name__)

class ApprovalStatus(Enum):
    """Status de aprovação"""
    APPROVED = "✅ APROVADO"
    REJECTED = "❌ NÃO APTO"
    UNDETERMINED = "⏳ INDETERMINADO"

class ApprovalLogic:
    """Lógica de aprovação para Seva"""
    
    # Campos críticos
    VEDANTA_CAMP_FIELD = "Você já participou de algum Vedanta Camp antes?"
    PSYCHOLOGICAL_FIELD = "Você tem algum impedimento psicológico que o impeça de fazer algum tipo de Seva? Se sim, comente."
    PHYSICAL_FIELD = "Você tem algum impedimento físico que o impeça de fazer algum tipo de Seva? Se sim, comente."
    TDAH_FIELD = "Você tem TDAH, dislexia ou autismo?"
    
    # Respostas que indicam "sim"
    YES_RESPONSES = ["sim", "yes", "s", "y", "verdadeiro", "true", "1"]
    NO_RESPONSES = ["não", "no", "n", "falso", "false", "0"]
    
    @staticmethod
    def check_approval(sevaka_data: Dict) -> Tuple[ApprovalStatus, str, Dict]:
        """
        Verifica e sugere aprovação baseado na lógica de critérios
        
        Args:
            sevaka_data: Dicionário com dados do Sevaka
        
        Returns:
            Tupla com (status, motivo, dados_críticos)
        """
        
        # Extrair dados críticos
        critical_data = ApprovalLogic._extract_critical_data(sevaka_data)
        
        # Verificar impedimentos (critério excludente)
        has_psychological = ApprovalLogic._check_yes_response(
            critical_data.get('psychological_impediment', '')
        )
        has_physical = ApprovalLogic._check_yes_response(
            critical_data.get('physical_impediment', '')
        )
        has_tdah = ApprovalLogic._check_yes_response(
            critical_data.get('tdah', '')
        )
        
        # Se tem algum impedimento, é rejeitado
        if has_psychological or has_physical or has_tdah:
            impediments = []
            if has_psychological:
                impediments.append("Impedimento psicológico")
            if has_physical:
                impediments.append("Impedimento físico")
            if has_tdah:
                impediments.append("TDAH/Dislexia/Autismo")
            
            reason = f"❌ Critério excludente detectado: {', '.join(impediments)}"
            return ApprovalStatus.REJECTED, reason, critical_data
        
        # Verificar experiência anterior em Vedanta Camp
        has_vedanta_experience = ApprovalLogic._check_yes_response(
            critical_data.get('vedanta_camp_experience', '')
        )
        
        if has_vedanta_experience:
            reason = "✅ Critério atendido: Experiência anterior em Vedanta Camp + Sem impedimentos"
            return ApprovalStatus.APPROVED, reason, critical_data
        else:
            reason = "⏳ Sem experiência anterior em Vedanta Camp. Decisão manual necessária."
            return ApprovalStatus.UNDETERMINED, reason, critical_data
    
    @staticmethod
    def _extract_critical_data(sevaka_data: Dict) -> Dict:
        """
        Extrai dados críticos do Sevaka
        
        Args:
            sevaka_data: Dados completos do Sevaka
        
        Returns:
            Dicionário com dados críticos
        """
        return {
            'first_name': sevaka_data.get('First name', 'Sevaka'),
            'last_name': sevaka_data.get('Last name', ''),
            'email': sevaka_data.get('Email', ''),
            'phone': sevaka_data.get('Phone number', ''),
            'vedanta_camp_experience': sevaka_data.get(ApprovalLogic.VEDANTA_CAMP_FIELD, ''),
            'psychological_impediment': sevaka_data.get(ApprovalLogic.PSYCHOLOGICAL_FIELD, ''),
            'physical_impediment': sevaka_data.get(ApprovalLogic.PHYSICAL_FIELD, ''),
            'tdah': sevaka_data.get(ApprovalLogic.TDAH_FIELD, ''),
            'habilidades': sevaka_data.get('Descreva, em poucas palavras, sua habilidade', ''),
            'motivacao': sevaka_data.get('Por que você gostaria de fazer Seva?', '')
        }
    
    @staticmethod
    def _check_yes_response(response: str) -> bool:
        """
        Verifica se uma resposta é "sim"
        
        Args:
            response: Resposta do formulário
        
        Returns:
            True se é "sim", False caso contrário
        """
        if not response:
            return False
        
        response_lower = str(response).lower().strip()
        
        # Verificar respostas positivas
        for yes_response in ApprovalLogic.YES_RESPONSES:
            if yes_response in response_lower:
                return True
        
        return False
    
    @staticmethod
    def format_critical_info(critical_data: Dict, approval_status: ApprovalStatus) -> str:
        """
        Formata informações críticas para exibição
        
        Args:
            critical_data: Dados críticos extraídos
            approval_status: Status de aprovação
        
        Returns:
            String formatada com informações críticas
        """
        first_name = critical_data.get('first_name', 'Sevaka')
        last_name = critical_data.get('last_name', '')
        full_name = f"{first_name} {last_name}".strip()
        
        vedanta_exp = critical_data.get('vedanta_camp_experience', 'N/A')
        psych_imp = critical_data.get('psychological_impediment', 'Não informado')
        phys_imp = critical_data.get('physical_impediment', 'Não informado')
        tdah = critical_data.get('tdah', 'Não informado')
        
        formatted = f"""
📋 **INFORMAÇÕES CRÍTICAS PARA APROVAÇÃO**

👤 **Sevaka:** {full_name}
📧 **Email:** {critical_data.get('email', 'N/A')}
📱 **Telefone:** {critical_data.get('phone', 'N/A')}

---

🎯 **CRITÉRIOS DE APROVAÇÃO:**

1️⃣ **Vedanta Camp Anterior:** {vedanta_exp}
2️⃣ **Impedimento Psicológico:** {psych_imp}
3️⃣ **Impedimento Físico:** {phys_imp}
4️⃣ **TDAH/Dislexia/Autismo:** {tdah}

---

💡 **SUGESTÃO DO SISTEMA:** {approval_status.value}

---

🎨 **Habilidades:** {critical_data.get('habilidades', 'N/A')}
💭 **Motivação:** {critical_data.get('motivacao', 'N/A')}
        """
        
        return formatted

# Exemplo de uso
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Teste 1: Aprovado
    test_data_1 = {
        'First name': 'João',
        'Last name': 'Silva',
        'Email': 'joao@example.com',
        'Phone number': '(11) 98765-4321',
        'Você já participou de algum Vedanta Camp antes?': 'Sim',
        'Você tem algum impedimento psicológico que o impeça de fazer algum tipo de Seva? Se sim, comente.': 'Não',
        'Você tem algum impedimento físico que o impeça de fazer algum tipo de Seva? Se sim, comente.': 'Não',
        'Você tem TDAH, dislexia ou autismo?': 'Não',
        'Descreva, em poucas palavras, sua habilidade': 'Liderança',
        'Por que você gostaria de fazer Seva?': 'Para servir'
    }
    
    status, reason, critical = ApprovalLogic.check_approval(test_data_1)
    print(f"Status: {status.value}")
    print(f"Motivo: {reason}")
    print(ApprovalLogic.format_critical_info(critical, status))
    
    print("\n" + "="*60 + "\n")
    
    # Teste 2: Rejeitado (impedimento)
    test_data_2 = {
        'First name': 'Maria',
        'Last name': 'Santos',
        'Email': 'maria@example.com',
        'Phone number': '(11) 99876-5432',
        'Você já participou de algum Vedanta Camp antes?': 'Sim',
        'Você tem algum impedimento psicológico que o impeça de fazer algum tipo de Seva? Se sim, comente.': 'Sim, tenho ansiedade',
        'Você tem algum impedimento físico que o impeça de fazer algum tipo de Seva? Se sim, comente.': 'Não',
        'Você tem TDAH, dislexia ou autismo?': 'Não',
        'Descreva, em poucas palavras, sua habilidade': 'Organização',
        'Por que você gostaria de fazer Seva?': 'Para crescer'
    }
    
    status, reason, critical = ApprovalLogic.check_approval(test_data_2)
    print(f"Status: {status.value}")
    print(f"Motivo: {reason}")
    print(ApprovalLogic.format_critical_info(critical, status))
    
    print("\n" + "="*60 + "\n")
    
    # Teste 3: Indeterminado (sem experiência)
    test_data_3 = {
        'First name': 'Pedro',
        'Last name': 'Costa',
        'Email': 'pedro@example.com',
        'Phone number': '(11) 91234-5678',
        'Você já participou de algum Vedanta Camp antes?': 'Não',
        'Você tem algum impedimento psicológico que o impeça de fazer algum tipo de Seva? Se sim, comente.': 'Não',
        'Você tem algum impedimento físico que o impeça de fazer algum tipo de Seva? Se sim, comente.': 'Não',
        'Você tem TDAH, dislexia ou autismo?': 'Não',
        'Descreva, em poucas palavras, sua habilidade': 'Criatividade',
        'Por que você gostaria de fazer Seva?': 'Interesse espiritual'
    }
    
    status, reason, critical = ApprovalLogic.check_approval(test_data_3)
    print(f"Status: {status.value}")
    print(f"Motivo: {reason}")
    print(ApprovalLogic.format_critical_info(critical, status))
