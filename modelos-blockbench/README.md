# 🧱 Modelos Blockbench criados a partir das suas referências

Feitos seguindo **exatamente a estrutura dos seus 2 modelos** (`Sideswipe GT V12`
e `Protoforma Decepticon`): formato `free`, textura única 1024×512 embutida,
hierarquia `<X>_Master → Modo_Robo → <PERSONAGEM>`, pivots nas juntas,
construção Endo+Blindagem espelhada `_E/_D`, modo veículo em grupos
segmentados sob o Master (padrão GT) e animações numeradas.

> São arquivos `.bbmodel` normais do Blockbench: abra, edite nas referências
> dos filmes do Michael Bay e refine pivots/keyframes à vontade — o padrão
> estrutural (nomes, hierarquia, escala) já está no lugar.

| Arquivo | O que é | Animações |
|---|---|---|
| `optimus-prime.bbmodel` | Optimus Prime (caminhão Peterbilt, chaminés, grelha, espada) | 14 (11 conversão / 12 retorno / 13 modo caminhão / 14 rodagem) |
| `bumblebee.bbmodel` | Bumblebee (Camaro amarelo, portas-asa) | 14 |
| `megatron.bbmodel` | Megatron (Fusion Cannon, asas de jato Cybertroniano) | 14 |
| `starscream.bbmodel` | Starscream (F-22, lemes duplos, Null-Rays) | 14 |
| `arca.bbmodel` | 🚀 A Arca (nave Autobot) | 01_Cruzeiro (loop) |
| `nemesis.bbmodel` | 🛸 Nemesis (nave Decepticon) | 01_Cruzeiro (loop) |

Todos já estão convertidos no mod (`tools/bbmodel_para_geckolib.py`) e validados
(`tools/validar_bbmodel.py`): sem erros de textura/UV. As únicas lentes-mesh da
Protoforma foram herdadas (2 por personagem) — ver `../docs/ERROS_MODELOS.md`.
As animações de conversão são um v1: os segmentos do veículo já estão na pose
final e aparecem via scale + dobra do robô copiada do seu `09_Conversao_GT`;
refine as keyframes no Blockbench para uma transformação totalmente dobrada.

## v2 — refeitos do zero (2026-12-26)
Os 6 modelos acima foram refeitos do zero por `tools/criar_models_v2.py` (sem clonar
a forma da Protoforma; Só o estilo de modelagem/textura das referências):
- optimus-prime: 199 cubos, 28 grupos, 8 animações (Peterbilt 379 sem carreta)
- bumblebee: 166 cubos, 27 grupos, 8 animações (Camaro fastback)
- megatron: 188 cubos, 23 grupos, 8 animações (Fusion Cannon no braço direito)
- starscream: 151 cubos, 20 grupos, 8 animações (cone nasal até a pelve, F-22)
- arca: 37 cubos · nemesis: 39 cubos (1 animação `01_Cruzeiro` cada)
Prints multi-ângulo em `docs/previews/`. Regenerar: `python3 tools/criar_models_v2.py`.

## v3 — posturas + detalhes (2026-12-26)
Mesmos 6 modelos com postura (braços em A, cotovelos dobrados, corcunda do Megatron)
e detalhes extras estilo Sideswipe/Protoforma: optimus-prime 249 cubos, bumblebee 207,
megatron 233, starscream 195, arca 51, nemesis 58. Prints em `docs/previews/`.

## v4 — comparação com Sideswipe/Protoforma (2026-12-26)
Placas segmentadas inclinadas por todo o corpo, dedos/garras articulados,
pistões e barbatanas estilo referência: optimus-prime 361 cubos (43% rotacionados),
bumblebee 319 (52%), megatron 344 (52%), starscream 305 (57%), arca 59, nemesis 67.
Prints das referências (com malhas) em `docs/previews/Sideswipe-ref.png` / `Protoforma-ref.png`.

## Optimus v7 — padrão Sideswipe/Protoforma (2026-12-26)
Só o Optimus nesta rodada: 676 cubos, 60% rotacionados, placas segmentadas
inclinadas (robô e caminhão Peterbilt do filme). Demais modelos seguem na v4.
