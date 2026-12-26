# 🛠️ Guia Blockbench — como criar os próximos Transformers no mesmo padrão

> Regra do projeto: **todo modelo 3D nasce no Blockbench (manual), nunca gerado
> por código.** Scripts aqui só *convertem* (bbmodel→Geckolib) e *validam*.

## Passo a passo (replicando Sideswipe GT V12 + Protoforma)

### 1. Projeto novo
1. Blockbench → **File → New Model → Generic** (formato livre, igual aos 2 modelos).
2. `resolution` **1024×512**; crie **1 textura só** (ex.: `optimus.png`) e embuta no .bbmodel.
3. Cor de exibição dos elementos: uma cor só por modelo (Sideswipe usa a cor `3`).

### 2. Hierarquia (copie da Protoforma — é o template)
```
<NOME>_Master                     origin 0,0,0
└─ Modo_Robo                      origin 0,62,0
   └─ <NOME> • <FILME>            origin 0,61.5,0
      ├─ Tronco                   origin 0,65.5,0
      │   ├─ Endo_Torax / Coluna_Vertebral / Nucleo_Central
      │   ├─ Blindagem_Torax_E / _D  ·  Costas_E / _D
      │   ├─ Pescoco (0,86.8,-1.6) → Cabeça (0,89.8,-2.8): Cranio, Mandibula, Optica_E/D, Antena_E/D
      │   ├─ Ombro_E/D (origens ±15,84.8,-0.8)
      │   └─ Braço_E/D (±15.8,83.4,-0.8) → Antebraço_E/D (±24,67.8,0.8) → Mão_E/D (±28.8,53,-2.4)
      │         (Endo_* + Blindagem_* + dedos separados, 3 cubos por dedo)
      └─ Pelve                    origin 0,63,0
          └─ Coxa_E/D (±7.2,60.8,0) → Canela_E/D (±11.8,44.2,-2.4) → Pé_E/D (±14,11.4,0)
                (Endo_* + Blindagem_* + Tornozelo/Garras/Calcanhar)
└─ (modo veículo: grupos flat segmentados sob o *_Master, todos com origin y=62,
    igual ao GT_Master do Sideswipe — ou presos nas Ancoras_Veiculo da Protoforma)
```
Pivots: **Delete > Position pivots** de cada grupo exatamente na junta (valores acima).
É o que faz braço/perna/cabeça dobrarem certo nas animações.

### 3. Construir (o jeito dos modelos)
1. **Esqueleto primeiro** (`Endo_*`): coluna de vértebras, caixa torácica, pistões
   (cilindro = anel+base+haste+ponta), articulações (rotores/juntas).
2. **Blindagem depois** (`Blindagem_*`, `Carroceria_*`): placas finas rotacionadas
   imitando a carroceria do veículo dos filmes (referência visual do Michael Bay).
3. Um lado pronto → **duplique o grupo inteiro**, inverta X (mirror tool do
   Blockbench nos elementos) e renomeie sufixo `_E`↔`_D`.
4. **Rotação vai no cubo** (grupo fica `[0,0,0]`): arraste/rote o cubo em torno
   do seu `origin`. Peças curvas/orgânicas (lentes, faróis detalhe) podem ser
   **mesh** — sabendo que elas não entram no Minecraft (só no viewer).
5. **UV manual**: pinte a textura na aba Paint, mapeie face a face
   (`autouv=0`), retângulos enfileirados em linhas na folha 1024×512.
   Evite espessuras < 0,5 (z-fighting no jogo) e UV fora da folha.

### 4. Animações (aba Animation, `snapping=60`, linear)
Ordem dos modelos: `01_Pose_Neutra`, `02_Repouso`(loop 3,6s), `03_Pose_A_Template`,
`04_Caminhada`, `05_Corrida`, `06_Pulo`, `07_Ataque_1_Golpe`, `08_Ataque_2_Combo`,
`09_Ataque_3_Pesado`, `10_Pose_Acao` — e, se houver modo veículo (Sideswipe):
`09_Conversao_GT`/`10_Retorno_deslizante`/`11_Modo_carro`, rodagem/drift/turbo,
batalha, lâminas, portas. Esconder peça = keyframe de **scale 0.0001**.

### 5. Salvar, validar, converter
```bash
python3 tools/validar_bbmodel.py modelos-referencia/<novo>.bbmodel      # erros de textura/UV/animação
python3 tools/bbmodel_para_geckolib.py modelos-referencia/<novo>.bbmodel <id>  # gera geo/anim/textura do mod
```
Depois confira o modelo no **viewer/** (ele lê o .bbmodel original, meshes inclusos)
e rode o mod (`mod/README.md`). Nomes novos: prefira `_` e ausência de acentos
(ex.: `Braco_E`) — o conversor sanitiza, mas assim o nome no jogo bate 1:1.

## Próximos modelos (núcleo 2007) — veículo do filme → âncoras da Protoforma
Optimus/Peterbilt 379, Bumblebee/Camaro 2007, Ironhide/GMC Topkick, Ratchet/Hummer H2
ambulância, Jazz/Pontiac Solstice × Megatron/Seeker, Starscream/F-22, Barricade/Saleen,
Bonecrusher/MRAP, Blackout/MH-53J, Skorponok. Naves (A Arca, Nemesis, Seeker):
mesma hierarquia `*_Master`, pivot único `origem y=62`, textura 1024×512.
