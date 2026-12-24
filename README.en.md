# Código Antigo com Agente / Prenda Antes de Mudar

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

[![Código Antigo com Agente](guia/assets/banner-en.jpg)](https://inematds.github.io/codigo-antigo-com-agente/guia/en/)

## What it is

You want to change a program without losing a rule nobody remembers to explain. This free kit includes a batch of fictional orders, the old program’s responses, two rewrites, and a program that compares each response. You can follow the example [in the guide](https://inematds.github.io/codigo-antigo-com-agente/guia/en/) or repeat the comparison on your computer with Python.

## Getting started

Open the kit folder in a terminal-based AI assistant and paste this request.

> Run the comparison on the sample orders by following this README, without modifying the legacy code or the frozen output. Report in English how many orders changed in each rewrite and explain the first difference. Treat execution errors separately from differences in behavior.

To follow along without installing anything, read the guide. To run the comparison locally, download the kit from the [repository](https://github.com/inematds/codigo-antigo-com-agente). The setup instructions and commands are below.

---

[Build from scratch](PLAYBOOK.en.md) · [Prompts for Claude Code and Codex](PROMPTS.md) (in Portuguese) · [Recorded run](medicao.txt)

The `base` order is worth R$ 100. With the discount, it drops to R$ 90. Would you charge for shipping? The direct rewrite charges R$ 8. The old program uses the gross amount and waives the shipping fee. The characterization test captures that decision before any changes.

## Learning path

A characterization test records an observed response so you can check it later. Freezing stores the order and its response together. The direct rewrite is deliberately simplified to show differences.

Read the routine in [legado.py](legado.py), follow an order in [casos.jsonl](casos.jsonl), and look up the same ID in [congelado.json](congelado.json). Compare [direta.py](direta.py) and [caracterizada.py](caracterizada.py) once you understand what the batch measures. The legacy program is a Python simulation with working variables and decisions made in sequence. It does not require GnuCOBOL. Use Python 3.8 or later with just the standard library.

## How much it costs

The guide and the kit are free, and comparing the orders on your computer with Python costs nothing. You only spend anything if you ask a terminal AI tool for help: it uses your plan's usage limit. The kit doesn't call any paid service.

- **🧠 AI:** It's optional. With the kit's prompts, the terminal AI tool reads the rules, rewrites the program, and explains the differences. This uses your plan's usage limit.
- **⚙️ Software, no AI:** Python saves the old program's responses, compares the rewritten versions, and runs the tests. Everything happens on your computer, with no AI usage.

## What’s in the kit

This kit helps you practice saving the legacy program’s responses and finding what changed after a rewrite, using sample orders. Here’s what you get:

**Main components**

- **[Program that compares each response](lote.py)**: saves the legacy program’s responses and shows which fields changed in the new version for each order.
- **[Sample legacy program](legado.py)**: calculates an order’s discount, shipping cost, and total by simulating a legacy billing routine in Python.
- **[Batch of 13 sample orders](casos.jsonl)**: includes typical orders and edge cases, such as a zero purchase amount, a fraction of a cent, and pickup at the counter.
- **[Frozen output](congelado.json)**: keeps each order alongside the legacy program’s response so you can use it as the baseline for comparison.
- **[Direct rewrite](direta.py)**: simplifies the rules on purpose and changes the responses for 6 of the 13 orders so you can see the differences.
- **[Characterized rewrite](caracterizada.py)**: breaks the decision logic into easy-to-read parts and matches the legacy program’s responses for all 13 orders.

**What else is included**

- **[Four prompts for your AI (in Portuguese)](PROMPTS.md)**: guides the AI in your terminal through four steps to map the rules, save the responses, rewrite the program, and check the results.
- **[Playbook for building from scratch](PLAYBOOK.en.md)**: walks you through building the example from an empty folder, with the code, commands, and expected results.
- **[Legacy program test](test_caracterizacao.py)**: checks that the legacy program still produces the same responses as the frozen output.
- **[Kit tests](test_kit.py)**: check the rewrite’s rules, the comparison, and the error messages for invalid input files.
- **[Sample run results](medicao.txt)**: shows the results from an actual run of all three versions so you can compare them with your own.

## The process from start to finish

Use a Linux terminal. On Windows, you can use WSL with Python or follow the example in the guide.

Run each command separately from the root of the kit.

1. 🧠 Identify the fields and boundary values with `cat legado.py casos.jsonl`. Find where the program decides on discounts and shipping, and locate the `base` order.
2. ⚙️ Reproduce the baseline with `python3 lote.py congelar --base replica.json` and `cmp replica.json congelado.json`. Use an unused filename each time. The playbook uses `python3 lote.py congelar` in the empty folder. Expect `congelados=13` and no output from `cmp`. Verify `sha256sum congelado.json` against `medicao.txt` before comparing.
3. ⚙️ Before rewriting, validate the baseline with `python3 -m unittest -v test_caracterizacao` and `python3 lote.py legado`.
4. 🧠 Examine both implementations with `cat direta.py caracterizada.py`. To build other implementations, follow step 3 in `PROMPTS.md`. Compare which amount each version uses to decide on shipping.
5. ⚙️ Run `python3 lote.py direta`. Expect exit code 1. Read each field and group the lines by order.
6. ⚙️ Run `python3 lote.py caracterizada` and `python3 -m unittest -v`. Expect exit code 0 and nine passing tests.
7. 🧠 Compare your results with `cat medicao.txt`. Before accepting a change to a rule, confirm the intended behavior with the person responsible for the business rules.

## Measurement on 23/12/2026 at 14h08, UTC−03

| Routine | Orders | Orders with differences | Fields with differences | Exit code |
|---|---:|---:|---:|---:|
| Legacy | 13 | 0 | 0 | 0 |
| Direct rewrite | 13 | 6 | 13 | 1 |
| Characterized rewrite | 13 | 0 | 0 | 0 |

**Five distinct rules explain the differences in the direct rewrite.** The differences were classified manually. Each row below describes a decision that can change independently in the control implementation. Values are in cents.

| Legacy decision | Case that isolates it | Legacy → direct rewrite | Counterexample or boundary case |
|---|---|---|---|
| Trim whitespace and convert the type to uppercase | cadastro | discount 500 → 0 | vip |
| Drop fractional cents from the discount | fracao | discount 500 → 501 | vip |
| Determine shipping from the gross amount | base | shipping 0 → 800 | abaixo, limite |
| Cap the discount at 1500 | excesso | discount 1500 → 1501 | teto |
| Reject a zero-value order without charging for shipping | zero | RECUSADO → OK, total 0 → 800 | minimo |

`combinado` repeats the `cadastro` mismatch and also includes fractional cents and pickup. The total reflects the changes in the other fields. Each ID is counted once. Pickup in `balcao` works in both rewrites and is excluded from the count of rules with differences.

The same author created the synthetic batch, the deliberately simplified control implementation, and the solution that had access to the examples. The legacy program generated the baseline before the rewrites. This is a teaching demonstration without an independent trial or an estimate of agent effectiveness. Preserving behavior can also preserve a defect.

## Technical setup

Use Python 3.8 or later in the folder you downloaded. The standard library is sufficient. The order file uses JSONL, with one JSON object per line. To run the comparison, follow the process above.

### Command-line contract

`python3 lote.py {congelar,legado,direta,caracterizada} [--casos ARQUIVO] [--base ARQUIVO]`

Use one action at a time. Each UTF-8 line contains a JSON object with a unique ID (ASCII letters, digits, hyphens, or underscores), a nonnegative integer gross amount in cents, a string type, and a Boolean pickup flag. The type V identifies VIP orders. The baseline stores inputs and results by ID. Lines can appear in any order. For a different batch, freeze the baseline in a separate file and pass both paths when running comparisons.

- 0 means the baseline was written or the comparison found no differences.
- 1 means values differ in otherwise valid outputs. The terminal displays the ID, field, expected value, and actual value.
- 2 means a usage, read, structure, or processing error occurred. The diagnostic goes to standard error. Fix the error before interpreting the batch results.

The comparison uses the baseline on disk. Check its integrity by running `sha256sum congelado.json` and comparing the result with the value in `medicao.txt`. Changing the baseline to make a version pass invalidates the measurement.
