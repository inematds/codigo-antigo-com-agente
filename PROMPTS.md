# Prompts para Claude Code ou Codex

Use um bloco por vez na pasta de trabalho. A regra comum a todos é trabalhar só com arquivos locais do exercício e Python 3 padrão. Sem rede, APIs, credenciais, modelos locais ou publicação.

## 1. Mapear

> Leia legado.py e casos.jsonl sem editar. Siga um pedido do bruto ao total. Liste campos, unidades, ordem das decisões e efeitos externos. Para cada hipótese, proponha duas entradas que a distingam da alternativa mais próxima. Separe o que leu do que mediu. Pare antes de reescrever.

## 2. Caracterizar

> Trabalhe antes de criar as versões novas. Prepare casos sintéticos com IDs únicos, incluindo limites e combinações. Implemente ou use lote.py para gravar entradas e saídas reais de legado.processar em JSON com criação exclusiva. Rode python3 lote.py congelar apenas se a base ainda não existir. Se existir, preserve-a. Crie test_caracterizacao.py com unittest, rode python3 -m unittest -v test_caracterizacao e python3 lote.py legado. Registre data, contagem e resultado. Pare se houver erro ou diferença.

## 3. Reescrever

> Confirme primeiro a caracterização. Em direta.py faça um controle didático que aceite só V literal, arredonde o desconto sem teto, use o líquido para frete e aceite zero. Em caracterizada.py separe as decisões observadas em código legível. Exponha processar(pedido) nas duas. Use inteiros, sem consultar IDs, importar o legado ou ler a base nas rotinas. Preserve dados, legado e testes. Rode o conferidor nas duas versões e ajuste apenas a caracterizada para reproduzir as decisões observadas.

## 4. Conferir

> Execute python3 lote.py para legado, direta e caracterizada separadamente. Registre a data local e os códigos de saída. Trate 2 como erro e 1 como divergência. Rode python3 -m unittest -v. Liste IDs, campos e valores. Agrupe por decisão usando casos isolados, sem contar o total derivado como nova regra. Relate o alcance dos testes, os casos que faltam e como o controle foi construído. Não modifique a base nem atribua os resultados a um ensaio independente.
