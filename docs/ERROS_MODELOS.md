# ❌ Erros encontrados nos modelos (e o que fazer)

Relatórios brutos: `docs/relatorios/validacao-sideswipe.md`, `validacao-protoforma.md`.

## Veredito geral
Os dois .bbmodel estão **internamente íntegros**: textura real = declarada
(1024×512, embutida), **zero UV fora da folha**, zero cubo inválido, zero
referência quebrada no outliner, zero animator órfão/divergente, zero keyframe
fora do tempo. Não há erro de textura a corrigir nos arquivos.

## Problemas (compatibilidade Blockbench → Minecraft)

| # | Problema | Sideswipe | Protoforma | Solução no mod |
|---|---|---|---|---|
| 1 | Formato `free` (não é bedrock/geckolib) | sim | sim | `tools/bbmodel_para_geckolib.py` converte bones/cubos/animações |
| 2 | Meshes incompatíveis com o jogo (3308 faces / 24 faces) | **64 meshes** (Peitoral GT, Óptica esculpida, Máscara segmentada...) | **2** (Lente optica E/D) | aparecem no viewer; no jogo são ignoradas. Para entrarem no jogo: remodelar essas peças como cubos finos no Blockbench |
| 3 | Nomes de grupo com espaço/acentos/`•` (inválidos p/ Geckolib) | 24 (`Braço D`, `SIDESWIPE • ROTF`...) | 14 (`Cabeça`, `Pé E`...) | conversor sanitiza (`Braco_D`); mapa em `docs/relatorios/nomes-bones/` |
| 4 | Cubos muito finos (<0,5) → z-fighting | 796 | 40 | aceito no viewer; no jogo pode cintilar — refinar no Blockbench se incomodar |
| 5 | Sem animação de transformação/modo veículo | não (tem 09/10/11) | **sim** — `Ancoras_Veiculo` vazias | modelar o carro no Blockbench (ver `docs/BLOCKBENCH_GUIA.md`) |
| 6 | Escala: 104 / 115 unidades de altura | 6,5 blocos | 7,2 blocos | hitbox de "mech" gigante; ajustar no Blockbench se quiser menor |
| 7 | 56.231 keyframes (15.181 só de scale 0.0001) | sim | não (7.495) | arquivo convertido tem 2,1 MB; ok, mas animações novas podem simplificar o truque de scale |

## Nos próximos modelos, evite
- Mesh onde o jogo precisa ver (ópticas/peitoral) → use cubos rotacionados.
- Espaços e acentos nos nomes dos grupos → `Braco_E`, `Blindagem_Coxa_D`.
- Espessura < 0,5 e UV colado na borda da folha 1024×512.
- Esquecer o `Modo_carro`/conversão e as âncoras do veículo.
