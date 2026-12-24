# Código Antigo com Agente / Prenda Antes de Mudar

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

[![Código Antigo com Agente](guia/assets/banner.jpg)](https://inematds.github.io/codigo-antigo-com-agente/guia/)

## O que é

Você quer mudar o programa sem perder uma regra que ninguém lembra de explicar. Este kit gratuito reúne um lote de pedidos fictícios, suas respostas no programa antigo, duas reescritas e um programa que compara cada resposta. Você pode acompanhar o exemplo [no guia](https://inematds.github.io/codigo-antigo-com-agente/guia/) ou repetir a comparação no seu computador com Python.

## Como começar

Em uma IA de terminal, abra a pasta do kit e cole este pedido.

> Execute a comparação dos pedidos de exemplo seguindo este README, sem modificar o legado nem a saída congelada. Informe em português quantos pedidos mudaram em cada reescrita e explique a primeira diferença. Trate erros de execução separadamente de diferenças de comportamento.

Para acompanhar sem instalar, leia o guia. Para rodar localmente, baixe pelo [repositório](https://github.com/inematds/codigo-antigo-com-agente). A instalação e os comandos estão abaixo.

---

[Construir do zero](PLAYBOOK.md) · [Prompts para Claude Code e Codex](PROMPTS.md) · [Execução registrada](medicao.txt)

O pedido `base` vale R$ 100. Com o desconto, cai para R$ 90. Você cobraria frete? A reescrita direta cobra R$ 8. O programa antigo usa o valor bruto e dispensa o frete. O teste de caracterização guarda essa decisão antes de qualquer mudança.

## Trilha

Um teste de caracterização registra uma resposta observada para poder conferi-la depois. Congelar é guardar juntos o pedido e sua resposta. A reescrita direta é um controle deliberadamente simplificado para produzir diferenças no exercício.

Leia a rotina em [legado.py](legado.py), siga um pedido em [casos.jsonl](casos.jsonl) e procure o mesmo ID em [congelado.json](congelado.json). Compare [direta.py](direta.py) e [caracterizada.py](caracterizada.py) só depois de entender o que o lote mede. O legado é uma simulação em Python com variáveis de trabalho e decisões em sequência. Não requer GnuCOBOL. Use Python 3.8 ou superior, só com a biblioteca padrão.

## Quanto custa

O guia e o kit são gratuitos, e comparar os pedidos no seu computador com Python não custa nada. Só há gasto se você pedir ajuda a uma IA de terminal: ela usa o limite do seu plano. O kit não chama nenhum serviço pago.

- **🧠 IA:** É opcional. Com os prompts do kit, a IA de terminal lê as regras, reescreve o programa e explica as diferenças. Isso gasta o limite do seu plano.
- **⚙️ Programa, sem IA:** O Python guarda as respostas do programa antigo, compara as reescritas e roda os testes. Tudo no seu computador, sem gastar IA.

## O que vem no kit

Este kit serve para você treinar, com pedidos fictícios, como guardar as respostas de um programa antigo e achar o que mudou depois da reescrita. Para isso, você recebe:

**As peças principais**

- **[Programa que compara as respostas](lote.py)**: grava as respostas do programa antigo e mostra, pedido por pedido, cada campo que mudou na nova versão.
- **[Programa antigo de exemplo](legado.py)**: calcula desconto, frete e total de um pedido, imitando em Python uma rotina antiga de faturamento.
- **[Lote de 13 pedidos fictícios](casos.jsonl)**: reúne pedidos comuns e casos de limite, como valor zero, fração de centavo e retirada no balcão.
- **[Respostas congeladas](congelado.json)**: guarda cada pedido junto com a resposta do programa antigo, para servir de base na comparação.
- **[Reescrita direta](direta.py)**: simplifica as regras de propósito e muda a resposta de 6 dos 13 pedidos, para você ver as diferenças.
- **[Reescrita que preserva as regras](caracterizada.py)**: separa as decisões em partes fáceis de ler e repete as respostas antigas nos 13 pedidos do lote.

**O que vem junto**

- **[Quatro prompts para a sua IA](PROMPTS.md)**: orienta a IA de terminal em quatro etapas: mapear, registrar as respostas, reescrever e conferir.
- **[Playbook para construir do zero](PLAYBOOK.md)**: ensina a montar o exemplo desde a pasta vazia, com o código, os comandos e o resultado esperado.
- **[Teste do programa antigo](test_caracterizacao.py)**: confere se o programa antigo ainda dá as mesmas respostas que foram congeladas.
- **[Testes do kit](test_kit.py)**: confere as regras da reescrita, a comparação e os avisos de erro quando o arquivo de entrada é inválido.
- **[Registro da medição](medicao.txt)**: mostra o resultado de uma rodada real com as três versões, para você comparar com a sua.

## O processo, do início ao fim

Use um terminal Linux. No Windows, você pode usar o WSL com Python ou acompanhar o exemplo no guia.

Na raiz do kit, execute cada comando separadamente.

1. 🧠 Mapeie os campos e os limites com `cat legado.py casos.jsonl`. Encontre onde desconto e frete são decididos e localize o pedido `base`.
2. ⚙️ Reproduza a base com `python3 lote.py congelar --base replica.json` e `cmp replica.json congelado.json`. Espere `congelados=13` da gravação e nenhuma saída de `cmp`. Confira `sha256sum congelado.json` com a linha correspondente em `medicao.txt` antes de comparar. Use um nome livre a cada repetição. O playbook usa `python3 lote.py congelar` na pasta vazia.
3. ⚙️ Antes de reescrever, valide com `python3 -m unittest -v test_caracterizacao` e `python3 lote.py legado`.
4. 🧠 Examine as duas implementações com `cat direta.py caracterizada.py`. Compare qual valor cada versão usa para decidir o frete. Para construir outras, siga o passo 3 de `PROMPTS.md`.
5. ⚙️ Rode `python3 lote.py direta`. O código 1 é esperado. Leia cada campo e agrupe as linhas por pedido.
6. ⚙️ Rode `python3 lote.py caracterizada` e `python3 -m unittest -v`. Espere código 0 e nove testes passando.
7. 🧠 Compare com `cat medicao.txt`. Antes de aceitar mudança em uma regra, confirme a intenção com quem responde pelo negócio.

## Medição de 23/12/2026 às 14h08, UTC−03

| Rotina | Pedidos | Pedidos divergentes | Campos divergentes | Código |
|---|---:|---:|---:|---:|
| Legado | 13 | 0 | 0 | 0 |
| Direta | 13 | 6 | 13 | 1 |
| Caracterizada | 13 | 0 | 0 | 0 |

**Cinco regras distintas explicam as diferenças da direta.** A classificação é manual. Cada linha abaixo descreve uma decisão que pode mudar sozinha no controle. Valores em centavos.

| Decisão do legado | Caso que a isola | Legado → direta | Contraprova ou limite |
|---|---|---|---|
| Remover espaços e converter tipo para maiúsculas | cadastro | desconto 500 → 0 | vip |
| Descartar fração de centavo no desconto | fracao | desconto 500 → 501 | vip |
| Avaliar frete pelo bruto | base | frete 0 → 800 | abaixo, limite |
| Limitar desconto a 1500 | excesso | desconto 1500 → 1501 | teto |
| Recusar pedido de valor zero sem cobrar frete | zero | RECUSADO → OK, total 0 → 800 | minimo |

`combinado` repete a falha de cadastro e inclui fração e retirada. O total acompanha os outros campos. Cada ID conta uma vez. Retirada em `balcao` funciona nas duas versões e fica fora da contagem de regras divergentes.

O mesmo autor construiu o lote sintético, o controle deliberadamente simplificado e a solução com acesso aos exemplos. A base foi gerada pelo legado antes das reescritas. É uma demonstração didática, sem ensaio independente ou estimativa de eficácia de agentes. Preservar um comportamento também pode preservar um defeito.

## Instalação técnica

Use Python 3.8 ou superior na pasta baixada. A biblioteca padrão já basta. O arquivo de pedidos usa JSONL, um objeto JSON por linha. Para rodar a comparação, siga a seção de processo.

### Contrato do terminal

`python3 lote.py {congelar,legado,direta,caracterizada} [--casos ARQUIVO] [--base ARQUIVO]`

Use uma ação por vez. Cada linha UTF-8 contém um objeto JSON com ID único (letras ASCII, dígitos, hífen ou sublinhado), bruto inteiro não negativo em centavos, tipo textual e retirada booleana. O tipo V identifica VIP. A base guarda entradas e resultados por ID. A ordem das linhas pode mudar. Para outro lote, congele em outro arquivo e passe os dois caminhos nas comparações.

- 0 indica gravação ou comparação sem diferenças.
- 1 indica diferenças de valores em saídas válidas. O terminal mostra ID, campo, esperado e obtido.
- 2 indica erro de uso, leitura, estrutura ou processamento. O diagnóstico vai para a saída de erro. Corrija antes de interpretar o lote.

A comparação usa a base em disco. Confira a integridade com `sha256sum congelado.json` e o valor em `medicao.txt`. Alterar a base para aprovar uma versão invalida a medição.
