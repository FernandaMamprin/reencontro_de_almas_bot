#!/usr/bin/env python3
"""
Módulo de gerenciamento de grupos
Agrupa Sevakas por data de disponibilidade (domingo a sexta)
"""

import logging
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)

class GroupManager:
    """Gerencia agrupamento de Sevakas por data de disponibilidade"""
    
    AVAILABILITY_FIELD = "disponibilidade"
    MIN_GROUP_SIZE = 6
    MAX_GROUP_SIZE = 10
    NOTIFICATION_THRESHOLD = 10  # Notificar quando grupo completa
    
    def __init__(self):
        """Inicializa o gerenciador de grupos"""
        self.groups = defaultdict(list)  # {data_inicio: [sevakas]}
        self.group_status = {}  # {data_inicio: {'count': int, 'notified': bool}}
    
    @staticmethod
    def parse_availability_date(availability_str: str) -> Tuple[str, str]:
        """
        Converte string de disponibilidade em período (domingo a sexta)
        
        Args:
            availability_str: String com data/período (ex: "20/03/2026" ou "20/03 a 25/03")
        
        Returns:
            Tupla (data_inicio, data_fim) no formato YYYY-MM-DD
        """
        if not availability_str:
            return None, None
        
        try:
            availability_str = availability_str.strip()
            
            # Se contém "a", é um período
            if " a " in availability_str.lower():
                parts = availability_str.lower().split(" a ")
                start_str = parts[0].strip()
                end_str = parts[1].strip()
            else:
                # Se é uma data única, usamos como início
                start_str = availability_str
                end_str = None
            
            # Converter para datetime
            start_date = GroupManager._parse_date(start_str)
            
            if end_str:
                end_date = GroupManager._parse_date(end_str)
            else:
                # Se não tem fim, assumimos que vai até sexta da mesma semana
                end_date = GroupManager._get_friday_of_week(start_date)
            
            # Garantir que começa no domingo
            start_date = GroupManager._get_sunday_of_week(start_date)
            
            # Garantir que termina na sexta
            end_date = GroupManager._get_friday_of_week(end_date)
            
            return start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')
        
        except Exception as e:
            logger.error(f"Erro ao parsear data de disponibilidade: {e}")
            return None, None
    
    @staticmethod
    def _parse_date(date_str: str) -> datetime:
        """
        Converte string de data em datetime
        Suporta formatos: DD/MM/YYYY, DD/MM/YY, DD-MM-YYYY, etc.
        
        Args:
            date_str: String com data
        
        Returns:
            datetime object
        """
        date_str = date_str.strip()
        
        # Tentar diferentes formatos
        formats = [
            '%d/%m/%Y',
            '%d/%m/%y',
            '%d-%m-%Y',
            '%d-%m-%y',
            '%Y-%m-%d',
            '%d.%m.%Y',
            '%d.%m.%y'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        raise ValueError(f"Não consegui converter a data: {date_str}")
    
    @staticmethod
    def _get_sunday_of_week(date: datetime) -> datetime:
        """
        Retorna o domingo da semana da data fornecida
        
        Args:
            date: datetime object
        
        Returns:
            datetime do domingo
        """
        # weekday(): 0=segunda, 6=domingo
        days_since_sunday = (date.weekday() + 1) % 7
        return date - timedelta(days=days_since_sunday)
    
    @staticmethod
    def _get_friday_of_week(date: datetime) -> datetime:
        """
        Retorna a sexta-feira da semana da data fornecida
        
        Args:
            date: datetime object
        
        Returns:
            datetime da sexta-feira
        """
        # weekday(): 0=segunda, 4=sexta, 6=domingo
        sunday = GroupManager._get_sunday_of_week(date)
        return sunday + timedelta(days=5)  # Domingo + 5 dias = Sexta
    
    def add_sevaka_to_group(self, sevaka_data: Dict) -> Tuple[str, str]:
        """
        Adiciona um Sevaka a um grupo baseado na disponibilidade
        
        Args:
            sevaka_data: Dicionário com dados do Sevaka
        
        Returns:
            Tupla (data_inicio, data_fim) do grupo
        """
        # Extrair disponibilidade
        availability = sevaka_data.get(self.AVAILABILITY_FIELD, '')
        
        if not availability:
            logger.warning(f"Sevaka {sevaka_data.get('First name', 'Unknown')} sem disponibilidade")
            return None, None
        
        # Parsear data
        start_date, end_date = self.parse_availability_date(availability)
        
        if not start_date or not end_date:
            logger.warning(f"Não consegui parsear disponibilidade: {availability}")
            return None, None
        
        # Usar start_date como chave do grupo
        group_key = start_date
        
        # Adicionar Sevaka ao grupo
        self.groups[group_key].append(sevaka_data)
        
        # Atualizar status do grupo
        if group_key not in self.group_status:
            self.group_status[group_key] = {
                'count': 0,
                'notified': False,
                'end_date': end_date
            }
        
        self.group_status[group_key]['count'] = len(self.groups[group_key])
        
        logger.info(f"Sevaka {sevaka_data.get('First name', 'Unknown')} adicionado ao grupo {group_key}")
        
        return start_date, end_date
    
    def get_group_summary(self) -> str:
        """
        Retorna um resumo formatado de todos os grupos
        
        Returns:
            String com resumo dos grupos
        """
        if not self.groups:
            return "📊 **Nenhum grupo criado ainda.**"
        
        summary = "📊 **RESUMO DOS GRUPOS**\n\n"
        
        # Ordenar grupos por data
        sorted_groups = sorted(self.group_status.items())
        
        for group_key, status in sorted_groups:
            start_date = datetime.strptime(group_key, '%Y-%m-%d')
            end_date = datetime.strptime(status['end_date'], '%Y-%m-%d')
            
            count = status['count']
            notified = "🔔" if status['notified'] else ""
            
            # Determinar status do grupo
            if count >= self.NOTIFICATION_THRESHOLD:
                group_status_icon = "✅ COMPLETO"
            elif count >= self.MIN_GROUP_SIZE:
                group_status_icon = "🟡 QUASE COMPLETO"
            else:
                group_status_icon = "🟢 ABERTO"
            
            summary += f"**{group_key} a {status['end_date']}** {notified}\n"
            summary += f"  Status: {group_status_icon}\n"
            summary += f"  Sevakas: {count}/{self.NOTIFICATION_THRESHOLD}\n"
            summary += f"  Progresso: {'█' * (count // 2)}{'░' * ((self.NOTIFICATION_THRESHOLD - count) // 2)}\n\n"
        
        return summary
    
    def get_group_details(self, group_key: str) -> str:
        """
        Retorna detalhes de um grupo específico
        
        Args:
            group_key: Data de início do grupo (YYYY-MM-DD)
        
        Returns:
            String com detalhes do grupo
        """
        if group_key not in self.groups:
            return f"❌ Grupo {group_key} não encontrado."
        
        group = self.groups[group_key]
        status = self.group_status[group_key]
        
        details = f"👥 **GRUPO: {group_key} a {status['end_date']}**\n\n"
        details += f"📋 **Total de Sevakas:** {len(group)}/{self.NOTIFICATION_THRESHOLD}\n\n"
        
        details += "**Membros:**\n"
        for idx, sevaka in enumerate(group, 1):
            name = f"{sevaka.get('First name', 'N/A')} {sevaka.get('Last name', '')}".strip()
            email = sevaka.get('Email', 'N/A')
            phone = sevaka.get('Phone number', 'N/A')
            details += f"{idx}. {name}\n   📧 {email} | 📱 {phone}\n"
        
        return details
    
    def check_group_completion(self) -> List[Tuple[str, str]]:
        """
        Verifica quais grupos completaram (10 pessoas)
        
        Returns:
            Lista de tuplas (group_key, notification_message) dos grupos que completaram
        """
        completed_groups = []
        
        for group_key, status in self.group_status.items():
            if status['count'] >= self.NOTIFICATION_THRESHOLD and not status['notified']:
                end_date = status['end_date']
                message = f"""
🎉 **GRUPO COMPLETO!**

Período: {group_key} a {end_date}
Total de Sevakas: {status['count']}/{self.NOTIFICATION_THRESHOLD}

O grupo atingiu o número máximo de participantes!
Você pode começar a preparar o evento para este período.
                """
                completed_groups.append((group_key, message))
                status['notified'] = True
        
        return completed_groups
    
    def get_groups_by_status(self) -> Dict[str, List[str]]:
        """
        Retorna grupos agrupados por status
        
        Returns:
            Dicionário com grupos por status
        """
        groups_by_status = {
            'completo': [],
            'quase_completo': [],
            'aberto': []
        }
        
        for group_key, status in self.group_status.items():
            count = status['count']
            
            if count >= self.NOTIFICATION_THRESHOLD:
                groups_by_status['completo'].append(group_key)
            elif count >= self.MIN_GROUP_SIZE:
                groups_by_status['quase_completo'].append(group_key)
            else:
                groups_by_status['aberto'].append(group_key)
        
        return groups_by_status
    
    def get_group_for_date(self, date_str: str) -> str:
        """
        Retorna a chave do grupo para uma data específica
        
        Args:
            date_str: Data no formato YYYY-MM-DD
        
        Returns:
            Chave do grupo (data_inicio)
        """
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d')
            sunday = self._get_sunday_of_week(date)
            return sunday.strftime('%Y-%m-%d')
        except Exception as e:
            logger.error(f"Erro ao obter grupo para data: {e}")
            return None

# Exemplo de uso
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    manager = GroupManager()
    
    # Teste 1: Adicionar Sevakas
    print("=" * 70)
    print("TESTE 1: ADICIONAR SEVAKAS A GRUPOS")
    print("=" * 70)
    
    sevakas = [
        {
            'First name': 'João',
            'Last name': 'Silva',
            'Email': 'joao@example.com',
            'Phone number': '(11) 98765-4321',
            'disponibilidade': '20/03/2026'
        },
        {
            'First name': 'Maria',
            'Last name': 'Santos',
            'Email': 'maria@example.com',
            'Phone number': '(11) 99876-5432',
            'disponibilidade': '20/03 a 25/03/2026'
        },
        {
            'First name': 'Pedro',
            'Last name': 'Costa',
            'Email': 'pedro@example.com',
            'Phone number': '(11) 91234-5678',
            'disponibilidade': '27/03/2026'
        }
    ]
    
    for sevaka in sevakas:
        start, end = manager.add_sevaka_to_group(sevaka)
        print(f"✅ {sevaka['First name']} adicionado ao grupo {start} a {end}")
    
    print()
    
    # Teste 2: Resumo dos grupos
    print("=" * 70)
    print("TESTE 2: RESUMO DOS GRUPOS")
    print("=" * 70)
    print(manager.get_group_summary())
    
    # Teste 3: Detalhes de um grupo
    print("=" * 70)
    print("TESTE 3: DETALHES DE UM GRUPO")
    print("=" * 70)
    print(manager.get_group_details('2026-03-15'))
    
    # Teste 4: Verificar completação
    print("=" * 70)
    print("TESTE 4: VERIFICAR COMPLETAÇÃO DE GRUPOS")
    print("=" * 70)
    completed = manager.check_group_completion()
    if completed:
        for group_key, message in completed:
            print(f"Grupo {group_key}:{message}")
    else:
        print("Nenhum grupo completado ainda.")
