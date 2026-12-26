# 🤖 TransformersMOD — mod Minecraft 1.21.1 (NeoForge + GeckoLib)

Transformers dos filmes do Michael Bay: **transformação animada robô↔veículo**,
armas de Energon, dimensão **Cybertron**, minérios e itens.

> ⚠️ Modelos 3D **não** são gerados por código: o mod usa os `.bbmodel` feitos
> no Blockbench em `../modelos-referencia/`, convertidos por
> `../tools/bbmodel_para_geckolib.py` (bones/cubos/animações + textura original).
> Veja `../docs/BLOCKBENCH_GUIA.md` para criar os próximos no mesmo padrão.

## Como compilar e jogar
**Pelo GitHub (recomendado):** todo push nesta branch dispara o workflow
**Build TransformersMOD** (`.github/workflows/build-mod.yml`) — ele compila
com JDK 21 + Gradle 8.8 e publica o `.jar` como artifact
`transformersmod-jar` na página do run (Actions → run → Artifacts).
Se falhar, o log do erro fica comentado no commit do push.
✅ **Build verde confirmado** (run 51998118993, ~3min30) — artifact
`transformersmod-jar` de 62,8 MB publicado. Para jogar: Actions → run →
Artifacts → baixar → jogar o `.jar` na pasta `mods` do NeoForge 1.21.1
(com GeckoLib 4.7.x instalado).

Local: JDK 21 + Gradle 8.8+ (ou IntelliJ com JDK 21).
```bash
cd mod
gradle wrapper --gradle-version 8.8   # só na 1ª vez (gera o gradlew)
./gradlew runClient                   # jogo de testes
./gradlew build                       # .jar em build/libs/
```

## Conteúdo
**Entidades (modelos do Blockbench)**
- **Sideswipe** (`Sideswipe-GT-V12.bbmodel`, 42 animações): robô↔Corvette GT
  com `09_Conversao_GT`/`10_Retorno_deslizante`/`11_Modo_carro`, rodagem,
  ataque duplo, lâminas. Altura 6,5 blocos.
- **Protoforma Decepticon** (`protoforma.bbmodel`): template de robô — idle,
  caminhada, corrida, pulo, 3 ataques. **Sem modo veículo ainda** (âncoras
  vazias no modelo; ver `../docs/ERROS_MODELOS.md`).
- **Optimus Prime, Bumblebee, Megatron, Starscream** (`../modelos-blockbench/*.bbmodel`):
  robôs no padrão da Protoforma com acessórios próprios (chaminés do Optimus,
  portas-asa do Bee, Fusion Cannon do Megatron, asas/nariz do Starscream) e
  **modo veículo em segmentos GT** (caminhão+carreta, Camaro, jatos) com
  animações `11_Conversao_Veiculo`/`12_Retorno_Robo`/`13_Modo_Veiculo`/`14_Rodagem`.
  Shift+clique transforma; monte no modo veículo para dirigir.
- **🚀 A Arca e 🛸 Nemesis** (`../modelos-blockbench/arca|nemesis.bbmodel`):
  naves capitais — clique direito monta, voo segue para onde você olhar.

**Como usar os Transformers**
- **Shift + botão direito** no Transformer → transformar (animado).
  Recarga de 5 s; com o **AllSpark** no inventário é instantâneo.
- **Botão direito** (modo carro) → montar e dirigir olhando para onde quer ir.
- Ovo invocador na aba criativa *TransformersMOD* ou na dimensão Cybertron.

**Itens**: AllSpark, Núcleo de Transformação, Pulso Ion Blaster, Fusion Cannon
(projétil de íon), Lâmina de Energon, Estabilizador Dimensional, Fragmento/
Cristal/Energon Bruto, Barra de Cybertronium, ovos dos Transformers.

**Blocos**: Minério de Energon (pedra + deepslate, gera no mundo e em Cybertron),
Bloco de Energon, Metal de Cybertron, Solo de Cybertron, Bloco do AllSpark.

**Dimensão Cybertron**: item *Estabilizador Dimensional* teleporta (clique normal).
Bioma único com Protoformas (e Sideswipes raros) + minério de Energon.
O terreno usa as configurações `minecraft:overworld` com o bioma do mod —
para um terreno 100% metálico próprio, crie `worldgen/noise_settings/cybertron.json`
no Blockbench... *(no editor de dados)* a partir do overworld.json vanilla.

## Limitações conhecidas (honestas)
1. **Meshes fora do jogo**: as 64 meshes do Sideswipe e 2 da Protoforma
   aparecem no viewer 3D, mas o Minecraft (só cubos) as ignora — no jogo
   faltam peitoral GT/ópticas esculpidas/máscara e as lentes. Corrigir
   remodelando essas peças como cubos no Blockbench.
2. **Naves**: A Arca e a Nemesis já existem como modelos Blockbench em
   `../modelos-blockbench/` (v1: casco/ponte/motores/torres) e como entidades
   voadoras montáveis. Seekers individuais virão dos modelos de jato.
3. Dirigir = andar para onde o jogador olha (sem física de carro completa).
4. Step de geração de terreno de Cybertron: validar com `/reload` te log
   na primeira execução; em caso de erro de codec na dimensão, o item
   avisa "Dimensão Cybertron não encontrada" em vez de crashar.

## Mapa de animações usadas (Sideswipe)
Idle `01_Repouso` · andar `29_Robo_parado` · ataque `08_Ataque_duplo` ·
transformar `09_Conversao_GT` → pose `11_Modo_carro` (rodagem `17_Rodagem`) ·
voltar `10_Retorno_deslizante`. Protoforma: `02_Repouso`, `04_Caminhada`, `07_Ataque_1_Golpe`.
