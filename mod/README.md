# 🤖 TransformersMOD — mod Minecraft 1.21.1 (NeoForge + GeckoLib)

Transformers dos filmes do Michael Bay: **transformação animada robô↔veículo**,
armas de Energon, dimensão **Cybertron**, minérios e itens.

> ⚠️ Modelos 3D **não** são gerados por código: o mod usa os `.bbmodel` feitos
> no Blockbench em `../modelos-referencia/`, convertidos por
> `../tools/bbmodel_para_geckolib.py` (bones/cubos/animações + textura original).
> Veja `../docs/BLOCKBENCH_GUIA.md` para criar os próximos no mesmo padrão.

## Como compilar e jogar
Pré-requisitos: **JDK 21** + Gradle 8.8+ (ou IntelliJ com JDK 21).
```bash
cd mod
gradle wrapper --gradle-version 8.8   # só na 1ª vez (gera o gradlew)
./gradlew runClient                   # jogo de testes
./gradlew build                       # .jar em build/libs/
```
> O ambiente onde este projeto foi montado não tem acesso aos repositórios
> Maven do NeoForge/Minecraft, então o primeiro `build` rode na sua máquina
> (internet normal). Versões pinadas em `gradle.properties`
> (`neoforge 21.1.203`, `geckolib 4.7.5`, `moddev 2.0.77-beta`) — se um
> artefato não resolver, ajuste para a versão vigente desses repos.

## Conteúdo
**Entidades (modelos do Blockbench)**
- **Sideswipe** (`Sideswipe-GT-V12.bbmodel`, 42 animações): robô↔Corvette GT
  com `09_Conversao_GT`/`10_Retorno_deslizante`/`11_Modo_carro`, rodagem,
  ataque duplo, lâminas. Altura 6,5 blocos.
- **Protoforma Decepticon** (`protoforma.bbmodel`): template de robô — idle,
  caminhada, corrida, pulo, 3 ataques. **Sem modo veículo ainda** (âncoras
  vazias no modelo; ver `../docs/ERROS_MODELOS.md`).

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
2. **Naves espaciais** (Arca/Nemesis/Seekers): ainda **não modeladas** —
   por regra do projeto, nascem no Blockbench (guia em `../docs/BLOCKBENCH_GUIA.md`),
   não por código. O teleporte para Cybertron já funciona.
3. Dirigir = andar para onde o jogador olha (sem física de carro completa).
4. Step de geração de terreno de Cybertron: validar com `/reload` te log
   na primeira execução; em caso de erro de codec na dimensão, o item
   avisa "Dimensão Cybertron não encontrada" em vez de crashar.

## Mapa de animações usadas (Sideswipe)
Idle `01_Repouso` · andar `29_Robo_parado` · ataque `08_Ataque_duplo` ·
transformar `09_Conversao_GT` → pose `11_Modo_carro` (rodagem `17_Rodagem`) ·
voltar `10_Retorno_deslizante`. Protoforma: `02_Repouso`, `04_Caminhada`, `07_Ataque_1_Golpe`.
