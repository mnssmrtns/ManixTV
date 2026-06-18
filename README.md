# 📺 Manix TV

[![Python](https://img.shields.io/badge/Python-3.10+-yellow?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen)]()

> Aplicativo desktop de streaming com tema Copa do Mundo Brasil 2026 🇧🇷🏆

---

## 📋 Sobre

**Manix TV** é um aplicativo desktop moderno de streaming desenvolvido em Python com interface gráfica CustomTkinter, seguindo o padrão arquitetural **MVC (Model-View-Controller)** para máxima modularidade e manutenibilidade.

### 🎨 Design & Estilo
- Paleta de cores: Verde (#009C3B) e Amarelo (#FFDF00) em homenagem ao Brasil
- Interface escura profissional com CustomTkinter
- Temas dinâmicos e responsivos

### ✨ Principais Funcionalidades
- ✅ Sistema de autenticação com criptografia bcrypt
- ✅ Catálogo de filmes e séries com integração IMDb
- ✅ Gerenciamento de usuários (admin, premium, básico)
- ✅ Sistema de assinaturas e pagamento (demonstração)
- ✅ Watchlist personalizada
- ✅ Búsca avançada de conteúdo

---

## 🛠️ Pré-requisitos

Antes de começar, certifique-se de ter instalado em seu sistema:

- **Python 3.10** ou superior
- **pip** (gerenciador de pacotes Python)

### ✔️ Verificar instalação
```bash
python --version
pip --version
```

---

## 📦 Instalação

### 1️⃣ Clonar ou Extrair o Projeto
```bash
# Se usando Git
git clone <seu-repositorio>
cd ManixTV

# Ou extrair o arquivo .zip
cd ManixTV
```

### 2️⃣ Criar Ambiente Virtual (Recomendado)
É altamente recomendado usar um ambiente virtual para evitar conflitos de dependências:

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Instalar Dependências
Com o ambiente virtual ativado, execute:

```bash
pip install -r requirements.txt
```

### 📋 Dependências do Projeto
As seguintes bibliotecas serão instaladas:
- **customtkinter** (≥5.2.0) - Framework GUI moderna
- **Pillow** (≥10.0.0) - Processamento de imagens
- **bcrypt** (≥4.0.0) - Criptografia de senhas
- **requests** - Cliente HTTP para APIs

Para ver as dependências instaladas:
```bash
pip list
```

---

## 🚀 Como Executar

```bash
python app.py
```

O aplicativo será iniciado com a tela de login. Use as credenciais padrão ou crie uma nova conta.

---

## 🔐 Credenciais Padrão (Admin)

Na primeira execução, o admin é criado automaticamente:

| Campo | Valor |
|-------|-------|
| **E-mail** | `admin@manixtv.com` |
| **Senha** | `admin123` |

> ⚠️ **Recomendação:** Altere a senha padrão após o primeiro acesso.

---

## 📁 Estrutura do Projeto

```
ManixTV/
├── 📄 app.py                    # Ponto de entrada (main)
├── 📄 config.py                 # Configurações globais
├── 📄 constants.py              # Constantes e variáveis estáticas
├── 📄 imdb_fetch.py             # Integração com IMDb
├── 📄 session.py                # Gerenciamento de sessão
├── 📄 widgets.py                # Componentes customizados
├── 📄 requirements.txt           # Dependências do projeto
├── 📄 session.json              # Dados de sessão (gerado)
│
├── 📂 Model/                    # Camada de Dados (MVC)
│   ├── __init__.py
│   ├── database.py              # Banco de dados principal
│   ├── filmDatabase.py          # CRUD de filmes
│   ├── serieDatabase.py         # CRUD de séries
│   └── UserDatabase.py          # CRUD de usuários
│
├── 📂 View/                     # Camada de Interface (MVC)
│   ├── __init__.py
│   ├── Screen_Home.py           # Tela inicial
│   ├── Screen_Login.py          # Tela de login
│   ├── Screen_RegisterUser.py   # Tela de registro
│   ├── Screen_Film.py           # Tela de filmes
│   └── Screen_Serie.py          # Tela de séries
│
├── 📂 Controller/               # Camada de Lógica (MVC)
│   ├── __init__.py
│   ├── HomeController.py        # Controle da home
│   ├── LoginController.py       # Controle de autenticação
│   ├── RegisterUserController.py # Controle de registro
│   ├── Film_controller.py       # Controle de filmes
│   └── Serie_controller.py      # Controle de séries
│
└── 📂 assets/                   # Recursos do projeto
    ├── capas/                   # Capas de filmes/séries
    ├── fotos/                   # Imagens diversas
    └── icons/                   # Ícones da interface
```

---

## 🔄 Fluxo de Uso

```
1. Inicie o app → Tela de Login
   ├─ Novo usuário? → Registre-se
   ├─ Usuário existente? → Faça login
   └─ Admin? → Use credenciais padrão
   
2. Após autenticação → Tela Home
   ├─ Procure filmes e séries
   ├─ Adicione à watchlist
   └─ Acesse sua conta
   
3. Selecione conteúdo → Detalhes
   └─ Visualize informações, elenco, ratings, etc.
```

---

## ⚙️ Configuração

Edite `config.py` e `constants.py` para personalizar:
- Cores e temas
- Credenciais padrão
- Parâmetros de banco de dados
- URLs de API

---

## ⚠️ Avisos Importantes

### 💳 Sistema de Pagamento
O sistema de pagamento é **100% fictício** e criado apenas para fins demonstrativos (trabalho educacional). 
- ❌ Nenhum dado financeiro é processado ou transmitido
- ✅ Qualquer número de cartão é aceito em modo demonstração
- 🔒 Nenhuma transação real ocorre

### 🔒 Segurança
- Senhas são criptografadas com bcrypt
- Dados sensíveis não são armazenados em arquivos de texto
- Ambiente virtual isolado recomendado

---

## 🛠️ Desenvolvimento

### Instalar em modo desenvolvimento:
```bash
pip install -r requirements.txt --upgrade
```

### Adicionar novas dependências:
```bash
pip install nova-biblioteca
pip freeze > requirements.txt
```

---

## 📝 Licença

Este projeto está sob a licença **MIT**. Veja o arquivo `LICENSE` para mais detalhes.

---

## 👨‍💻 Autor

Desenvolvido como projeto educacional para trabalho de curso.

---

## 🤝 Contribuições

Contribuições são bem-vindas! Para contribuir:
1. Faça um fork do repositório
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

---

## 📞 Suporte

Encontrou um bug? Abra uma [issue](../../issues) no GitHub.

---

**Desenvolvido com ❤️ para o Brasil** 🇧🇷

---

## Estrutura de pastas

```
ManixTV/
├── Model/
│   ├── database.py          # Classe base SQLite
│   ├── UserDatabase.py      # Usuários, histórico, favoritos, avaliações
│   ├── filmDatabase.py      # Filmes
│   └── serieDatabase.py     # Séries e episódios
├── View/
│   ├── Screen_Login.py      # Tela de login
│   ├── Screen_RegisterUser.py  # Cadastro com planos
│   ├── Screen_Home.py       # Home com sidebar, busca e admin panel
│   ├── Screen_Film.py       # Detalhe do filme
│   └── Screen_Serie.py      # Detalhe da série com navegação por episódios
├── Controller/
│   ├── LoginController.py
│   ├── RegisterUserController.py
│   ├── HomeController.py
│   ├── Film_controller.py
│   └── Serie_controller.py
├── assets/
│   ├── capas/               # Imagens de capa dos conteúdos
│   └── fotos/               # Fotos de perfil dos usuários
├── constants.py             # Paleta de cores e constantes globais
├── session.py               # Gerenciamento de sessão (session.json)
├── widgets.py               # Componentes reutilizáveis da UI
├── app.py                   # Entry point
├── requirements.txt
└── README.md
```

---

## Funcionalidades

### Usuário comum
- Cadastro com foto de perfil e plano (Gratuito / Basic / Premium)
- Login com sessão persistente
- Catálogo de filmes e séries
- Avaliação com 1-5 estrelas
- Comentários
- Favoritos
- Histórico de visualizações
- Busca global

### Admin
- Tudo do usuário comum +
- Adicionar filmes (YouTube URL, mp4, mkv)
- Adicionar séries com episódios
- Excluir usuários
- Moderar comentários

---

## Planos fictícios

| Plano   | Valor       | Benefícios         |
|---------|-------------|--------------------|
| Gratuito | R$ 0,00    | Acesso básico      |
| Basic    | R$ 9,90/mês | Sem anúncios       |
| Premium  | R$ 19,90/mês | 4K + Downloads    |

---

## Tecnologias
- **Python 3.10+**
- **CustomTkinter** — interface gráfica moderna
- **SQLite3** — bancos de dados locais
- **Pillow** — manipulação de imagens
- **bcrypt** — hash seguro de senhas
