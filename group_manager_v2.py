#!/usr/bin/env python3
"""
Módulo de gerenciamento de grupos - Versão 2
Agrupa Sevakas por data de disponibilidade (domingo a sexta)
Com melhor tratamento de datas
"""

import logging
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)

class GroupManagerV2:
    """Gerencia agrupamento de Sevakas por data de disponibilidade"""
    
    AVAILABILITY_FIELD = "disponibilidade"
    MIN_GROUP_SIZE = 6
    MAX_GROUP_SIZE = 10
    NOTIFICATION_THRESHOLD = 10
    
    def __init__(self):
        """Inicializa o gerenciador de grupos"""
        self.groups = defaultdict(list)
        self.group_status = {}
    
    @staticmethod
    def parse_availability_date(availability_str: str) -> Tuple[str, str]:
        """
        Converte string de disponibilidade em período (domingo a sexta)
        
        Args:
            availability_str: String com data/período
        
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
                start_str = availability_str
                end_str = None
            
            # Converter para datetime
            start_date = GroupManagerV2._parse_date(start_str)
            
            if end_str:
                end_date = GroupManagerV2._parse_date(end_str)
            else:
                end_date = GroupManagerV2._get_friday_of_week(start_date)
            
            # Garantir que começa no domingo
            start_date = GroupManagerV2._get_sunday_of_week(start_date)
            
            # Garantir que termina na sexta
            end_date = GroupManagerV2._get_friday_of_week(end_date)
            
            return start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')
        
        except Exception as e:
            logger.error(f"Erro ao parsear data: {e}")
            return None, None
    
    @staticmethod
    def _parse_date(date_str: str) -> datetime:
        """Converte string de data em datetime"""
        date_str = date_str.strip()
        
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
        
        # Tentar sem ano (assumir ano atual)
        try:
            dt = datetime.strptime(date_str, '%d/%m')
            return dt.replace(year=datetime.now().year)
        except ValueError:
            pass
        
        raise ValueError(f"Nao consegui converter a data: {date_str}")
    
    @staticmethod
    def _get_sunday_of_week(date: datetime) -> datetime:
        """Retorna o domingo da semana"""
        days_since_sunday = (date.weekday() + 1) % 7
        return date - timedelta(days=days_since_sunday)
    
    @staticmethod
    def _get_friday_of_week(date: datetime) -> datetime:
        """Retorna a sexta-feira da semana"""
        sunday = GroupManagerV2._get_sunday_of_week(date)
        return sunday + timedelta(days=5)
    
    def add_sevaka_to_group(self, sevaka_data: Dict) -> Tuple[str, str]:
        """Adiciona um Sevaka a um grupo"""
        availability = sevaka_data.get(self.AVAILABILITY_FIELD, '')
        
        if not availability:
            logger.warning(f"Sevaka sem disponibilidade")
            return None, None
        
        start_date, end_date = self.parse_availability_date(availability)
        
        if not start_date or not end_date:
            logger.warning(f"Nao consegui parsear: {availability}")
            return None, None
        
        group_key = start_date
        self.groups[group_key].append(sevaka_data)
        
        if group_key not in self.group_status:
            self.group_status[group_key] = {
                'count': 0,
                'notified': False,
                'end_date': end_date
            }
        
        self.group_status[group_key]['count'] = len(self.groups[group_key])
        
        logger.info(f"Sevaka adicionado ao grupo {group_key}")
        
        return start_date, end_date
    
    def get_group_summary(self) -> str:
        """Retorna um resumo formatado de todos os grupos"""
        if not self.groups:
            return "Nenhum grupo criado ainda."
        
        summary = "RESUMO DOS GRUPOS\n\n"
        
        sorted_groups = sorted(self.group_status.items())
        
        for group_key, status in sorted_groups:
            count = status['count']
            end_date = status['end_date']
            
            if count >= self.NOTIFICATION_THRESHOLD:
                group_status_icon = "COMPLETO"
            elif count >= self.MIN_GROUP_SIZE:
                group_status_icon = "QUASE COMPLETO"
            else:
                group_status_icon = "ABERTO"
            
            summary += f"{group_key} a {end_date}\n"
            summary += f"  Status: {group_status_icon}\n"
            summary += f"  Sevakas: {count}/{self.NOTIFICATION_THRESHOLD}\n\n"
        
        return summary
    
    def get_group_details(self, group_key: str) -> str:
        """Retorna detalhes de um grupo específico"""
        if group_key not in self.groups:
            return f"Grupo {group_key} nao encontrado."
        
        group = self.groups[group_key]
        status = self.group_status[group_key]
        
        details = f"GRUPO: {group_key} a {status['end_date']}\n\n"
        details += f"Total de Sevakas: {len(group)}/{self.NOTIFICATION_THRESHOLD}\n\n"
        
        details += "Membros:\n"
        for idx, sevaka in enumerate(group, 1):
            name = f"{sevaka.get('First name', 'N/A')} {sevaka.get('Last name', '')}".strip()
            email = sevaka.get('Email', 'N/A')
            phone = sevaka.get('Phone number', 'N/A')
            details += f"{idx}. {name}\n   Email: {email} | Telefone: {phone}\n"
        
        return details
    
    def check_group_completion(self) -> List[Tuple[str, str]]:
        """Verifica quais grupos completaram"""
        completed_groups = []
        
        for group_key, status in self.group_status.items():
            if status['count'] >= self.NOTIFICATION_THRESHOLD and not status['notified']:
                end_date = status['end_date']
                message = f"""
GRUPO COMPLETO!

Periodo: {group_key} a {end_date}
Total de Sevakas: {status['count']}/{self.NOTIFICATION_THRESHOLD}

O grupo atingiu o numero maximo de participantes!
Voce pode comecar a preparar o evento para este periodo.
                """
                completed_groups.append((group_key, message))
                status['notified'] = True
        
        return completed_groups
    
    def get_groups_by_status(self) -> Dict[str, List[str]]:
        """Retorna grupos agrupados por status"""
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

# Exemplo de uso
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    manager = GroupManagerV2()
    
    print("=" * 70)
    print("TESTE: ADICIONAR SEVAKAS A GRUPOS")
    print("=" * 70)
    
    sevakas = [
        {
            'First name': 'Joao',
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
        if start and end:
            print(f"OK: {sevaka['First name']} adicionado ao grupo {start} a {end}")
    
    print()
    print("=" * 70)
    print("RESUMO DOS GRUPOS")
    print("=" * 70)
    print(manager.get_group_summary())
