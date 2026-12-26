# TransformersMOD 🤖🚗

Mod de Minecraft dos Transformers dos filmes do **Michael Bay** (2007–2017):
transformação animada, armas, naves espaciais, planeta Cybertron e Energon.

## Decisões definidas

- **Minecraft 1.21.1 + NeoForge**
- Personagens iniciais: **núcleo do filme de 2007** (Optimus Prime, Bumblebee, Ironhide,
  Ratchet, Jazz × Megatron, Starscream, Barricade, Bonecrusher, Blackout, Skorponok)
- **Transformação animada** (Geckolib + keyframes do Blockbench)
- Entregas: viewer 3D de `.bbmodel` + mod Java + dimensão Cybertron (Energon etc.)

## ⏳ Passo atual — modelos de referência

Antes de criar os modelos novos, vou estudar **2 modelos** que serão colocados em:

👉 [`modelos-referencia/`](modelos-referencia/README.md)

A análise (grupos/pivots, cubos, texturas, animações, padrão de construção) fica em
[`docs/analise-modelos-referencia.md`](docs/analise-modelos-referencia.md) e a ferramenta
em [`tools/analisar_bbmodel.py`](tools/analisar_bbmodel.py) — os novos Transformers serão
construídos **copiando o jeito** desses dois modelos.

## Estrutura planejada

```
modelos-referencia/   # os 2 modelos pra analisar (entrar aqui!)
tools/                # analisador de .bbmodel
docs/                 # análise dos modelos
viewer/               # (depois) viewer 3D web pra .bbmodel
mod/                  # (depois) mod Minecraft 1.21.1 NeoForge
```
