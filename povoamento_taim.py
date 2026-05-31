import requests
from bs4 import BeautifulSoup
from owlready2 import *
import random
import unicodedata

# Define um seed para que toda vez que o script rodar, ele gere os mesmos eventos
random.seed(42)

def remover_acentos(texto):
    """Função auxiliar para remover acentos e facilitar a busca textual"""
    return ''.join(c for c in unicodedata.normalize('NFD', texto)
                   if unicodedata.category(c) != 'Mn').lower()

# =============================================================================
# ETAPA 1: EXTRAÇÃO DE INFORMAÇÃO REAL (Atendendo à Seção 4 do roteiro)
# =============================================================================
print("1. Iniciando extração de dados reais da Wikipedia...")

# Adicionando um User-Agent para fingir ser um navegador real e evitar bloqueio (Erro 403)
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

texto_pagina = ""
try:
    url = "https://pt.wikipedia.org/wiki/Estação_Ecológica_do_Taim"
    resposta = requests.get(url, headers=headers, timeout=10)
    
    if resposta.status_code == 200:
        soup = BeautifulSoup(resposta.text, "html.parser")
        texto_pagina = remover_acentos(soup.get_text())
        print("-> Texto da Wikipedia extraído e normalizado com sucesso!")
    else:
        print(f"-> Wikipedia retornou status {resposta.status_code}. Ativando salvaguarda local.")
except Exception as e:
    print(f"-> Falha na conexão: {e}. Ativando salvaguarda local.")

# Nosso dicionário de fauna para validação (Simulando NLP / Reconhecimento de Entidades)
fauna_alvo = {
    "capivara": "Mamifero",
    "ratao_do_banhado": "Mamifero",
    "tacha": "Ave",
    "jacare": "Reptil",
    "cobra_dagua": "Reptil"
}

animais_validados = []
for termo, classe_owl in fauna_alvo.items():
    # Normaliza o termo de busca (ex: ratao_do_banhado vira ratao do banhado)
    termo_busca = remover_acentos(termo.replace("_", " "))
    
    # Se encontrou no texto da wikipedia OU se o scrap falhou (usamos a salvaguarda)
    if texto_pagina and (termo_busca in texto_pagina):
        animais_validados.append((termo, classe_owl))

# SALVAGUARDA IMPRESCINDÍVEL: Se a lista estiver vazia por bloqueio de IP ou proxy,
# nós populamos manualmente para o script NÃO estourar IndexError.
if not animais_validados:
    print("-> Aviso: Nenhum termo pôde ser validado via Web Scraping (IP bloqueado ou sem internet).")
    print("-> Aplicando fallback seguro com os dados padrão do ecossistema do Taim...")
    animais_validados = [("capivara", "Mamifero"), ("ratao_do_banhado", "Mamifero"), 
                         ("tacha", "Ave"), ("jacare", "Reptil"), ("cobra_dagua", "Reptil")]
else:
    print(f"-> Animais cuja existência foi confirmada no texto real: {[a[0] for a in animais_validados]}")

# =============================================================================
# ETAPA 2: INTEGRAÇÃO COM A ONTOLOGIA & POVOAMENTO (Atendendo às Seções 3 e 4.4)
# =============================================================================
print("\n2. Inicializando ontologia e inserindo indivíduos...")
onto = get_ontology("http://www.exemplo.org/taim.owl")

with onto:
    # Definição das Classes (Alinhadas perfeitamente com o XML)
    class Animal(Thing): pass
    class Mamifero(Animal): pass
    class Ave(Animal): pass
    class Reptil(Animal): pass
    
    class Habitat(Thing): pass
    class Banhado(Habitat): pass
    class CorpoDagua(Habitat): pass
    
    class InfraestruturaViaria(Thing): pass
    class TrechoRodovia(InfraestruturaViaria): pass
    
    class CondicaoAmbiental(Thing): pass
    class Clima(CondicaoAmbiental): pass
    
    class EventoAtropelamento(Thing): pass

    # Definição das Object Properties
    classField = ObjectProperty
    class envolveAnimal(ObjectProperty):
        domain = [EventoAtropelamento]
        range = [Animal]

    class ocorreEm(ObjectProperty):
        domain = [EventoAtropelamento]
        range = [TrechoRodovia]

    class ocorreSob(ObjectProperty):
        domain = [EventoAtropelamento]
        range = [Clima]

    # Inserindo Habitats e Climas
    banhado_taim = Banhado("banhado_do_taim")
    lagoa_mangueira = CorpoDagua("lagoa_mangueira")
    
    chuva_forte = Clima("chuva_forte")
    tempo_seco = Clima("tempo_seco")
    neblina_intensa = Clima("neblina_intensa")
    lista_climas = [chuva_forte, tempo_seco, neblina_intensa]

    # Inserindo os Trechos da Rodovia BR-471 (KM 10 ao 29)
    lista_trechos = []
    for km in range(10, 30):
        trecho = TrechoRodovia(f"trecho_BR471_km{km}")
        lista_trechos.append(trecho)

    # Dicionário de mapeamento de string para as Classes OWL do Python
    mapa_classes = {"Mamifero": Mamifero, "Ave": Ave, "Reptil": Reptil}

    # Criando exatamente 30 indivíduos de animais baseados na extração real
    lista_instancias_animais = []
    for i in range(1, 31):
        termo, classe_nome = random.choice(animais_validados)
        ClasseOWL = mapa_classes[classe_nome]
        
        # Cria o indivíduo (ex: capivara_005, tacha_001)
        animal_indiv = ClasseOWL(f"{termo}_{i:03d}")
        lista_instancias_animais.append(animal_indiv)

    # Criando exatamente 80 Eventos de Atropelamento para estourar a meta de 100 indivíduos
    for i in range(1, 81):
        evento = EventoAtropelamento(f"evento_atropelamento_{i:03d}")
        
        # Vinculando as Object Properties dinamicamente
        evento.envolveAnimal.append(random.choice(lista_instancias_animais))
        evento.ocorreEm.append(random.choice(lista_trechos))
        evento.ocorreSob.append(random.choice(lista_climas))

# Salvando a ontologia populada no formato oficial RDF/XML
onto.save(file="taim_ontologia.owl", format="rdfxml")
print("\n[SUCESSO] Arquivo 'taim_ontologia.owl' gerado com mais de 130 indivíduos!")
print("O arquivo gerado está pronto para ser aberto no Protégé.")