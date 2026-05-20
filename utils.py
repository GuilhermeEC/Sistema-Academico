import re
from datetime import date, datetime

def formatar_cpf(cpf):
    """Formata CPF para exibição"""
    cpf = re.sub(r'[^0-9]', '', str(cpf))
    if len(cpf) == 11:
        return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
    return cpf

def validar_cpf(cpf):
    """Valida CPF"""
    cpf = re.sub(r'[^0-9]', '', str(cpf))
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    
    # Cálculo do primeiro dígito
    soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
    digito1 = 0 if soma % 11 < 2 else 11 - (soma % 11)
    
    # Cálculo do segundo dígito
    soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
    digito2 = 0 if soma % 11 < 2 else 11 - (soma % 11)
    
    return digito1 == int(cpf[9]) and digito2 == int(cpf[10])

def formatar_data(data):
    """Formata data para exibição"""
    if not data:
        return ""
    try:
        if '/' in data:
            return data
        data = re.sub(r'[^0-9]', '', data)
        if len(data) == 8:
            return f"{data[:2]}/{data[2:4]}/{data[4:]}"
    except:
        pass
    return data

def validar_data(data):
    """Valida data de nascimento"""
    try:
        dia, mes, ano = map(int, data.split('/'))
        data_obj = date(ano, mes, dia)
        ano_atual = datetime.now().year
        return 1900 <= ano <= ano_atual
    except:
        return False

def calcular_idade(data_nascimento):
    """Calcula idade a partir da data de nascimento"""
    try:
        dia, mes, ano = map(int, data_nascimento.split('/'))
        nascimento = date(ano, mes, dia)
        hoje = date.today()
        idade = hoje.year - nascimento.year
        if hoje.month < nascimento.month or (hoje.month == nascimento.month and hoje.day < nascimento.day):
            idade -= 1
        return idade
    except:
        return 0

def buscar_cep(cep):
    """Busca endereço pelo CEP usando API ViaCEP"""
    import requests
    cep = re.sub(r'[^0-9]', '', cep)
    if len(cep) != 8:
        return None
    
    try:
        response = requests.get(f"https://viacep.com.br/ws/{cep}/json/", timeout=10)
        if response.status_code == 200:
            dados = response.json()
            if "erro" not in dados:
                return {
                    'logradouro': dados.get('logradouro', ''),
                    'bairro': dados.get('bairro', ''),
                    'cidade': dados.get('localidade', ''),
                    'estado': dados.get('uf', '')
                }
    except:
        pass
    return None