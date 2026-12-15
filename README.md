# Checklist Operacional

Aplicativo local para registrar uma conferência fictícia, identificar pendências e consultar as últimas verificações.

<p><img src="assets/python.svg" width="23" height="23" alt="python"> <img src="assets/sqlite.svg" width="23" height="23" alt="sqlite"></p>

## Contexto e problema

Etapas de conferência precisam gerar um registro consistente para que outra pessoa compreenda o estado e as pendências.

## Objetivos

Demonstrar a validação de uma ficha via API e recuperar verificações anteriores após reiniciar a aplicação.

## Participação profissional

Desenvolvi uma aplicação de apoio à validação de registros operacionais. A experiência incluiu interface, regras de validação e histórico.

## Tecnologias na experiência profissional

FastAPI, SQLAlchemy, PostgreSQL, React e Vite. A aplicação de origem também usa QR Code como parte do fluxo autorizado de conferência.

## Tecnologias na demonstração

Python, biblioteca HTTP padrão, SQLite, HTML e JavaScript.

## Arquitetura conceitual

```mermaid
flowchart LR
    Formulario --> API
    API --> Validacao
    Validacao --> SQLite
    SQLite --> Historico --> Formulario
```

## Decisões técnicas

O servidor valida o conteúdo recebido antes de gravá-lo. A rotina local usa consultas parametrizadas ao SQLite, limita o tamanho do corpo e exige a origem local para gravar formulários.

## Funcionamento

O formulário envia as etapas, a API enumera as pendências e registra a resposta. O navegador consulta até 30 verificações recentes.

## Desafios técnicos

Validar a mesma ficha independentemente do cliente, tratar estado incorreto e manter resultados estáveis entre execuções.

## Competências aplicadas

Projeto de formulários, validação de servidor, contratos de API, persistência e registro operacional.

## Funcionalidades

Interface acessível por teclado, API JSON, estados de conferência, histórico SQLite e identificação de pendências.

## Instalação e execução

Use Python 3.12.

```sh
python3 checklist.py --porta 8080 --banco ./checklist.sqlite3
```

Abra `http://127.0.0.1:8080`. Envie fichas pelo formulário e consulte o histórico na própria página.

## Testes

A suíte `python3 -m unittest -v` cobre entrada válida, validação HTTP e persistência. A sintaxe do JavaScript é conferida com `node --check app.js`.

## Limitações

A demonstração roda em loopback com dados fictícios. Leitura de QR Code, gestão de credenciais, autenticação multiusuário e exportações da aplicação profissional ficam fora deste exercício.

## Possíveis evoluções

Incluir versões de formulário, consulta paginada e exportação de registros fictícios.

Ícones de tecnologias do Devicon 2.18.0. [Licença dos ícones](assets/LICENSE-DEVICON.txt)
