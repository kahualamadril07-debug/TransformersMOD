# 🔍 Análise dos modelos de referência (estudados e copiados)

> Arquivos recebidos em `modelos-referencia/` (vieram da raiz da branch `main`:
> `Sideswipe-GT-V12.bbmodel` e `protoforma.bbmodel.txt` → renomeado para
> `protoforma.bbmodel`, pois o conteúdo é um `.bbmodel` válido).
> Validação completa: `docs/relatorios/validacao-sideswipe.md` e
> `docs/relatorios/validacao-protoforma.md` (`python3 tools/validar_bbmodel.py`).

## 1. Sideswipe GT | V12 — `Sideswipe-GT-V12.bbmodel` (12,0 MB)

Sideswipe do filme *Revenge of the Fallen* (2009), Corvette Stingray GT prateado.

| Item | Valor |
|---|---|
| Formato Blockbench | `free`, `format_version` 4.10 |
| Resolução / textura | 1024×512, 1 textura embutida `prata.png` (PNG real 1024×512, 116 KB) |
| Elementos | **1.572** (1.508 cubos + **64 meshes**) |
| Grupos/bones | **162**, profundidade máx. 7, nenhum nome duplicado |
| Caixa total | 79,29 × 104,04 × 37,97 un ≈ **6,5 blocos** de altura |
| Cubos com rotação própria | 1.161 de 1.508 (máx. 180°) |
| Animações | **42**, 56.231 keyframes (rotation 22.647 · position 18.403 · scale 15.181), todas `linear`, `snapping=60` |

### Estrutura (arvore copiada)

```
GT_Master (raiz, origin 0,0,0)
├─ Modo_Robo (origin y=62) └─ SIDESWIPE • ROTF
│   ├─ Tronco (15 cubos diretos + 7 grupos)
│   │  ├─ Carroceria D / Carroceria E (49 cubos cada — METADES ESPELHADAS)
│   │  ├─ Cabeça (80 cubos) + Viseira_E/D
│   │  ├─ Braço D/E → Antebraço D/E → Mão D/E (7 grupos de dedos/prismas)
│   │  └─ Coluna_E/D
│   └─ Pelve → Coxa D/E → Canela D/E → Patim D/E
├─ Eixo_E/Roda E, Eixo_D/Roda D (62 peças cada: Aro/Pneu/Perfil/Raio)
├─ Porta • E/D, Folha_E/D (+ Janela_*)
├─ Suspensao_E/D → GT_Roda_FE/FD, Pulso_Ion_E/D, Arco_E/D (armas!)
└─ ~117 grupos do MODO CARRO soltos sob GT_Master, segmentados:
   Dianteira_E00..E21, Cauda_*, Optica_*, Vidro_*, Fundo_*, Banco_*, Cabine_ *,
   Console, Volante, GT_bloco/GT_motor/GT_tunel, Chassi_central, Bloco_dianteiro (113),
   Bloco_traseiro (110), Ligacao_* — todos com origin y=62 (um pivot comum)
```

### Como a transformação funciona neste modelo
- O robô fica montado na estrutura `Modo_Robo`; as peças do carro são grupos
  **flat segmentados** (1–10 cubos por grupo) presos ao `GT_Master`.
- As animações `09_Conversao_GT` (2,3 s, 143 bones), `10_Retorno_deslizante`
  (2,15 s) e `11_Modo_carro` (1 s, pose final) movem/escalam esses grupos
  (truque do **scale 0.0001** para esconder peças: daí 15.181 keyframes de scale).
- Animações extras de gameplay: patinação/aceleração/frenagem/curvas/salto,
  `12_Voltar_maos` + `13_Formar_laminas` + `14_Laminas_ativas` (lâminas dos braços),
  batalha (`21_...`), turbo/drift, portas, máscara.
- As **meshes** ficam nas partes orgânicas/curvas: `Peitoral GT • D/E`,
  `Contorno da lanterna`, `Crista`, `Óptica esculpida`, `Máscara segmentada`
  (3.308 faces no total) — únicas partes que o Minecraft não consegue exibir.

## 2. Protoforma Decepticon | Template — `protoforma.bbmodel` (2,0 MB)

Esqueleto-template de robô Decepticon (base para montar qualquer personagem).

| Item | Valor |
|---|---|
| Formato | `free`, 4.10 |
| Textura | 1024×512, `proto_decepticon.png` embutida (299 KB) |
| Elementos | **674** (672 cubos + 2 meshes: `Lente optica E/D`) |
| Grupos | **85**, profundidade máx. 7 |
| Caixa | 67,2 × 114,82 × 26,52 un ≈ **7,2 blocos** |
| Animações | **10**, 7.495 keyframes (rotation 7.204 · position 291 — **sem scale**) |

### Estrutura (o template a copiar para personagens novos)

```
Proto_Master (0,0,0)
├─ Modo_Robo (y=62) └─ PROTOFORMA • DECEPTICON (y=61,5)
│   ├─ Tronco (y=65,5)
│   │  ├─ Endo_Torax (49) · Coluna_Vertebral (16) · Nucleo_Central (39)
│   │  ├─ Blindagem_Torax_E/D (16) · Costas_E/D (13)   ← camada externa espelhada
│   │  ├─ Pescoco (y=86,8) → Cabeça (y=89,8): Cranio, Mandibula, Optica_E/D, Antena_E/D
│   │  ├─ Ombro_E/D (y=84,8)
│   │  └─ Braço E/D (y=83,4) → Antebraço E/D (y=67,8) → Mão (y=53)
│   │        Endo_* (15) + Blindagem_* + dedos individuais (Polegar..Minimo)
│   └─ Pelve (y=63) → Coxa (y=60,8) → Canela (y=44,2) → Pé (y=11,4)
│         Endo_* + Blindagem_* + Tornozelo + Garras + Calcanhar
└─ Ancoras_Veiculo (y=62): Ancora_Capo_Peito, Ancora_Teto_Costas, Ancora_Porta_E/D,
   Ancora_Ombro_E/D, Ancora_Roda_Perna_E/D, Ancora_Escapamento  ← VAZIAS (só pivots)
```

**Padrão de construção = "endo + blindagem":** cada membro tem a camada interna
(`Endo_*`: pistões, anéis, hastes, colunas) e a camada externa espelhada
(`Blindagem_*`). Os lados são duplicados manualmente com sufixos `_E`/`_D`
(eixos X opostos), nunca "mirror" automático do Blockbench.

## 3. Padrões comuns (o "jeito de construir" que vou replicar)

1. **Formato `free`, 1 textura 1024×512**, UV manual (`autouv=0`) por face,
   retângulos enfileirados em linhas. Cor do elemento no Blockbench: Sideswipe
   tudo `3`; Protoforma paleta `8/4/7/0`.
2. **Raiz `*_Master` → `Modo_Robo` (origin y=62, altura do quadril) → `NOME • FILME`**
   → `Tronco` + `Pelve`. Pivots dos grupos **sempre nas juntas** (ombro, cotovelo,
   quadril, joelho, tornozelo, pescoço).
3. **Rotação mora no cubo/mesh, não no grupo** — todos os grupos têm rotação
   `[0,0,0]`; a pose nasce de milhares de cubos rotacionados (até 180°) em
   torno do `origin` do próprio cubo.
4. **Nomes em PT-BR descritivos com sufixo `_E/_D`** (ex.: `Blindagem_Coxa_E`,
   `Pistao abdomen E cil/anel/base/haste/ponta`).
5. **Animações numeradas `01_...` a `42_...`**, `snapping=60`, interpolação
   linear, loops nomeados `loop`/`hold`, canais rotation/position (+scale no GT).
6. **Escondendo peças com scale ~0** nas conversões (Sideswipe/GT).

## 4. Erros / incompatibilidades encontrados (verificação)

✅ **Internamente perfeitos:** PNGs reais = declarados (1024×512), **0 UV fora
da textura**, 0 índices inválidos, 0 cubos de tamanho ≤ 0, 0 órfãos no
outliner, 0 animators quebrados/divergentes, 0 keyframes fora do tempo.

❌ **Erros de compatibilidade com Minecraft (não são erros do modelo):**
1. **Formato `free`** → precisa converter para Geckolib (`tools/bbmodel_para_geckolib.py`).
2. **66 meshes** (64 Sideswipe + 2 Protoforma) — Minecraft só aceita cubos;
   no jogo essas peças somem (peitoral GT, ópticas esculpidas, máscaras, lentes).
   No **viewer 3D** elas aparecem normalmente.
3. **Nomes com espaço/acentos/`•`** (24 no Sideswipe, 14 na Protoforma) —
   o conversor sanitiza para `_[A-Za-z0-9]` (ex.: `Braço D` → `Braco_D`).
4. **796 cubos do Sideswipe com espessura < 0,5** — risco de z-fighting no jogo.
5. **Protoforma sem modo veículo**: grupo `Ancoras_Veiculo` vazio e nenhuma
   animação de transformação — é um template de robô, o carro deve ser
   modelado no Blockbench preso nessas âncoras (ver `docs/BLOCKBENCH_GUIA.md`).
6. Escala grande (6,5–7,2 blocos de altura) — tratada como "boss mech" no mod.

Detalhes completos em `docs/ERROS_MODELOS.md`.
