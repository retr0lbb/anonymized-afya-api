# Plano de Implementação Ajustado para Integração dos Projetos

## 🎯 Objetivo
Integrar o bot scraper e a API Flask em um único projeto funcional e simples, mantendo o código original do scraper e integrando-o ao fluxo da API. Ignorar funcionalidades relacionadas a AWS, HTTPS, ou atualizações/deleções nos endpoints.

---

## 🔖 Estrutura do Projeto
Manter uma estrutura modular para facilitar a compreensão e a manutenção do projeto. Com os ajustes, a estrutura será:

```
anonymized-afya-api/
├── app/                          # Código principal da aplicação
│   ├── __init__.py               # Inicializador do pacote
│   ├── bot/                      # Módulo para o bot scraper
│   │   ├── __init__.py
│   │   └── bot_service.py        # Código do bot scraper (sem modificações desnecessárias)
│   ├── api/                      # Lógica da API Flask
│   │   ├── __init__.py
│   │   └── endpoints.py          # Endpoint principais mantendo a funcionalidade original
│   └── utils/                    # Funções utilitárias (somente para expansões futuras)
├── output/                       # Diretório para arquivos gerados, ex.: merged.csv
├── config/                       # Configurações globais
│   ├── __init__.py
│   └── settings.py               # Configurações padrão substituindo o `.env`
├── spec/                         # Documentação (ex.: este plano)
├── requirements.txt              # Dependências do projeto
├── main.py                       # Script principal para rodar o app
└── README.md                     # Documentação explicando o projeto
```

---

## 📚 Passos do Desenvolvimento

#### 1. **Configuração Inicial**
- Criar **`config/settings.py`** para centralizar configurações:
  - Variáveis como `CSV_PATH` para o caminho do `merged.csv`.
  - Caso enfrente um valor indefinido ausente no `.env`, inclua um "default direto".

#### 2. **Integração do Bot Scraper**
- Copiar o código existente do scraper (o bot localizado em `botService.py`) para `app/bot/bot_service.py`, sem modificar a lógica.
- **Ajustar caminhos relacionados ao arquivo `merged.csv`:**
  - Tornar `output/merged.csv` configurável pelo `settings.py`:
    ```python
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DEFAULT_CSV = os.path.join(BASE_DIR, "output", "merged.csv")
    ```
  - Adicionar manipulação de exceções para arquivos CSV ausentes.

#### 3. **Integração com a API Flask**
- Construir a API dentro de `app/api/` com os seguintes módulos:

1. **`endpoints.py`:**
   - Manter endpoints mencionados:
     - `/doctors`:
       - **GET**: Listar médicos do `merged.csv`.
       - **POST**: Adicionar um médico ao `merged.csv`.
     - `/doctors/<crm>`:
       - **GET**: Conectar com o método `scrape_site` do scraper para buscar um médico.

   ```python
   from flask import Flask, jsonify, request
   from app.bot.bot_service import ScrapeService

   app = Flask(__name__)
   bot = ScrapeService()

   @app.route('/doctors/<crm>', methods=['GET'])
   def get_doctor(crm):
       doctor = bot.scrape_site(crm)
       if doctor:
           return jsonify({'crm': crm, 'name': doctor}), 200
       return jsonify({'error': 'CRM not found'}), 404
   ```

2. **`models.py`:**
   - Armazenar temporariamente os dados em in-memory (alternativamente no CSV com `csv.DictWriter`).

#### 4. **Gerenciamento de Bibliotecas**
- Criar `requirements.txt` com:
  - `Flask`
  - `Selenium`
  - `webdriver-manager`

#### 5. **Montagem do Script Principal**
- Criar `main.py` para gerenciar a integração:
  - Rodar o servidor Flask e fornecer instruções para iniciar o scraper.

   ```python
   from app.api.endpoints import app

   if __name__ == "__main__":
       app.run(debug=True)  # Rodar no modo debug
   ```

#### 6. **Documentação**
- Incluir um `README.md` detalhando:
  - Instalação de dependências.
  - Uso do projeto (inicialização, rotas da API e output do scraper).
  - Estrutura do diretório.

---

### ✏️ Detalhes Importantes
1. **Scraper Original:** O código do scraper será preservado, mas o caminho para o CSV será configurável.
2. **Funções Não Reimplementadas:** Como a pasta `utils` contém apenas um arquivo de gráfico dinâmico `.xlsx`, sua ausência não impactará o funcionamento principal.
3. **API Minimalista:** Não haverá suporte para `UPDATE` ou `DELETE` nas rotas, conforme solicitado.

---

### 🚨 Esclarecimentos Finais
Caso o plano esteja de acordo, começarei a implementação do projeto com base neste roadmap. Qualquer ajuste adicional pode ser comunicado no desenvolvimento.