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
