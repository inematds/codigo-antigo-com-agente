# Código Antigo com Agente / Prenda Antes de Mudar

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

[![Código Antigo com Agente](guia/assets/banner-es.jpg)](https://inematds.github.io/codigo-antigo-com-agente/guia/es/)

## Qué es

Quieres cambiar el programa sin perder una regla que nadie recuerda explicar. Este kit gratuito reúne un lote de pedidos ficticios, las respuestas del programa antiguo, dos reescrituras y un programa que compara cada respuesta. Puedes seguir el ejemplo [en la guía](https://inematds.github.io/codigo-antigo-com-agente/guia/es/) o repetir la comparación en tu computadora con Python.

## Cómo empezar

Abre la carpeta del kit en un asistente de IA para terminal y pega esta instrucción.

> Ejecuta la comparación de los pedidos de ejemplo siguiendo este README, sin modificar el programa antiguo ni la salida congelada. Indica en español cuántos pedidos cambiaron en cada reescritura y explica la primera diferencia. Trata los errores de ejecución por separado de las diferencias de comportamiento.

Para seguir el ejemplo sin instalar nada, lee la guía. Para ejecutarlo localmente, descarga el kit desde el [repositorio](https://github.com/inematds/codigo-antigo-com-agente). La instalación y los comandos están abajo.

---

[Construir desde cero](PLAYBOOK.es.md) · [Instrucciones para Claude Code y Codex](PROMPTS.md) (en portugués) · [Registro de ejecución](medicao.txt)

El pedido `base` vale R$ 100. Con el descuento, baja a R$ 90. ¿Cobrarías el envío? La reescritura directa cobra R$ 8. El programa antiguo usa el importe bruto y no cobra el envío. La prueba de caracterización registra esa decisión antes de hacer cambios.

## Ruta de aprendizaje

Una prueba de caracterización registra una respuesta observada para comprobarla después. Congelar es guardar juntos el pedido y su respuesta. La reescritura directa se simplificó a propósito para mostrar diferencias.

Lee la rutina en [legado.py](legado.py), sigue un pedido en [casos.jsonl](casos.jsonl) y busca el mismo ID en [congelado.json](congelado.json). Compara [direta.py](direta.py) y [caracterizada.py](caracterizada.py) una vez que entiendas qué mide el lote. El programa antiguo es una simulación en Python con variables de trabajo y decisiones en secuencia. No requiere GnuCOBOL. Usa Python 3.8 o superior con la biblioteca estándar.

## Cuánto cuesta

La guía y el kit son gratuitos, y comparar los pedidos en tu computadora con Python no cuesta nada. Solo hay gasto si le pides ayuda a una IA de terminal: usa el límite de tu plan. El kit no llama a ningún servicio de pago.

- **🧠 IA:** Es opcional. Con los prompts del kit, la IA de terminal lee las reglas, reescribe el programa y explica las diferencias. Eso gasta el límite de tu plan.
- **⚙️ Programa, sin IA:** Python guarda las respuestas del programa antiguo, compara las versiones reescritas y ejecuta las pruebas. Todo en tu computadora, sin gastar IA.

## Qué incluye el kit

Este kit te ayuda a practicar, con pedidos ficticios, cómo guardar las respuestas de un programa antiguo y detectar qué cambió después de la reescritura. Para eso, recibes lo siguiente:

**Los componentes principales**

- **[Programa que compara las respuestas](lote.py)**: registra las respuestas del programa antiguo y muestra, pedido por pedido, qué campos cambiaron en la nueva versión.
- **[Programa antiguo de ejemplo](legado.py)**: calcula el descuento, el costo de envío y el total de un pedido al simular en Python una rutina antigua de facturación.
- **[Conjunto de 13 pedidos ficticios](casos.jsonl)**: reúne pedidos típicos y casos poco comunes, como una compra de importe cero, una fracción de centavo y la recogida en el mostrador.
- **[Salida congelada](congelado.json)**: guarda cada pedido junto con la respuesta del programa antiguo para usarla como referencia en la comparación.
- **[Reescritura directa](direta.py)**: simplifica las reglas a propósito y cambia la respuesta de 6 de los 13 pedidos para que puedas ver las diferencias.
- **[Reescritura caracterizada](caracterizada.py)**: organiza las decisiones en partes fáciles de leer y reproduce las respuestas del programa antiguo en los 13 pedidos del conjunto.

**Qué más incluye el kit**

- **[Cuatro prompts para tu IA (en portugués)](PROMPTS.md)**: guía a la IA de la terminal en cuatro etapas para identificar las reglas, registrar las respuestas, reescribir el programa y verificar el resultado.
- **[Guía para construir el ejemplo desde cero](PLAYBOOK.es.md)**: te enseña a montar el ejemplo a partir de una carpeta vacía e incluye el código, los comandos y el resultado esperado.
- **[Prueba del programa antiguo](test_caracterizacao.py)**: verifica que el programa antiguo siga dando las mismas respuestas que se guardaron en la salida congelada.
- **[Pruebas del kit](test_kit.py)**: verifica las reglas de la reescritura, la comparación y los mensajes de error que aparecen cuando el archivo de entrada no es válido.
- **[Registro de resultados](medicao.txt)**: muestra el resultado de una ejecución real con las tres versiones para que puedas compararlo con el que obtengas en tu computadora.

## El proceso de principio a fin

Usa un terminal de Linux. En Windows, puedes usar WSL con Python o seguir el ejemplo en la guía.

En la raíz del kit, ejecuta cada comando por separado.

1. 🧠 Identifica los campos y los límites con `cat legado.py casos.jsonl`. Encuentra dónde se calcula el descuento y el envío, y localiza el pedido `base`.
2. ⚙️ Reproduce la base con `python3 lote.py congelar --base replica.json` y `cmp replica.json congelado.json`. Usa un nombre de archivo disponible cada vez que repitas el paso. El manual usa `python3 lote.py congelar` en la carpeta vacía. Espera `congelados=13` y ninguna salida de `cmp`. Antes de comparar, comprueba `sha256sum congelado.json` con `medicao.txt`.
3. ⚙️ Antes de reescribir, valida con `python3 -m unittest -v test_caracterizacao` y `python3 lote.py legado`.
4. 🧠 Examina las dos implementaciones con `cat direta.py caracterizada.py`. Para crear otras, sigue el paso 3 de `PROMPTS.md`. Compara qué importe usa cada versión para decidir el envío.
5. ⚙️ Ejecuta `python3 lote.py direta`. El código de salida esperado es 1. Lee cada campo y agrupa las líneas por pedido.
6. ⚙️ Ejecuta `python3 lote.py caracterizada` y `python3 -m unittest -v`. El código de salida esperado es 0 y deben pasar las nueve pruebas.
7. 🧠 Compara los resultados con `cat medicao.txt`. Antes de aceptar un cambio en una regla, confirma qué comportamiento se espera con la persona responsable del negocio.

## Medición del 23/12/2026 a las 14h08, UTC−03

| Rutina | Pedidos | Pedidos con diferencias | Campos con diferencias | Código |
|---|---:|---:|---:|---:|
| Programa antiguo | 13 | 0 | 0 | 0 |
| Reescritura directa | 13 | 6 | 13 | 1 |
| Reescritura caracterizada | 13 | 0 | 0 | 0 |

**Cinco reglas distintas explican las diferencias de la reescritura directa.** La clasificación es manual. Cada fila describe una decisión que puede cambiar de forma independiente en la versión de control. Los valores están en centavos.

| Decisión del programa antiguo | Caso que la aísla | Programa antiguo → reescritura directa | Contraprueba o límite |
|---|---|---|---|
| Eliminar espacios y convertir el tipo a mayúsculas | cadastro | descuento 500 → 0 | vip |
| Descartar la fracción de centavo del descuento | fracao | descuento 500 → 501 | vip |
| Calcular el envío según el importe bruto | base | envío 0 → 800 | abaixo, limite |
| Limitar el descuento a 1500 | excesso | descuento 1500 → 1501 | teto |
| Rechazar un pedido de importe cero sin cobrar el envío | zero | RECUSADO → OK, total 0 → 800 | minimo |

`combinado` repite el error de `cadastro` e incluye una fracción de centavo y la recogida. El total refleja los cambios en los demás campos. Cada ID cuenta una vez. La recogida en `balcao` funciona en ambas versiones y queda fuera del recuento de reglas con diferencias.

El mismo autor creó el lote sintético, la versión de control deliberadamente simplificada y la solución con acceso a los ejemplos. El programa antiguo generó la base antes de que se hicieran las reescrituras. Es una demostración didáctica, sin un ensayo independiente ni una estimación de la eficacia de los agentes. Conservar un comportamiento también puede conservar un defecto.

## Instalación técnica

Usa Python 3.8 o superior en la carpeta descargada. Basta con la biblioteca estándar. El archivo de pedidos usa JSONL, con un objeto JSON por línea. Para ejecutar la comparación, sigue los pasos de la sección del proceso.

### Contrato de la interfaz de línea de comandos

`python3 lote.py {congelar,legado,direta,caracterizada} [--casos ARQUIVO] [--base ARQUIVO]`

Usa una acción a la vez. Cada línea en UTF-8 contiene un objeto JSON con un ID único (letras ASCII, dígitos, guion o guion bajo), un importe bruto entero no negativo en centavos, un tipo de texto y un indicador booleano de recogida. El tipo V identifica a los VIP. La base guarda las entradas y los resultados por ID. El orden de las líneas puede cambiar. Para usar otro lote, congela sus resultados en otro archivo y pasa ambas rutas al ejecutar las comparaciones.

- 0 indica que se guardó la base o que la comparación se completó sin diferencias.
- 1 indica diferencias de valores en salidas válidas. La terminal muestra el ID, el campo, el valor esperado y el valor obtenido.
- 2 indica un error de uso, lectura, estructura o procesamiento. El diagnóstico se escribe en la salida de error. Corrige el problema antes de interpretar los resultados del lote.

La comparación usa la base guardada en disco. Para comprobar su integridad, ejecuta `sha256sum congelado.json` y compara el resultado con el valor registrado en `medicao.txt`. Modificar la base para que una versión pase la comparación invalida la medición.
