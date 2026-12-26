# 🔍 Análise dos modelos de referência

> Status: ⏳ **aguardando os 2 modelos** em `modelos-referencia/`
>
> Decisões já definidas: Minecraft **1.21.1 + NeoForge** · núcleo 2007 (11 personagens) ·
> transformação **animada (Geckolib + keyframes Blockbench)** · entrega viewer + mod + Cybertron em paralelo (após esta análise).

Preencher assim que os modelos chegarem (rodar `python3 tools/analisar_bbmodel.py modelos-referencia/*.bbmodel`):

## Modelo 01 — `________.bbmodel`

- Personagem/veículo:
- Formato Blockbench (`generic`/`java_block`/`bedrock`/geckolib):
- Resolução da textura:
- Total de cubos / grupos:
- Caixa total (bounding box):
- Pivots principais (tronco, cabeça, ombros, quadris...):
- Como a transformação é montada (se houver):
- Maneiras de construir que vou copiar: espessura de peças, simetria, detalhes, naming dos grupos/cubos
- Animações existentes:

## Modelo 02 — `________.bbmodel`

- (idem)

## Padrão que vou replicar nos Transformers do Michael Bay

- [ ] Naming de grupos/bones (ex.: `torso`, `head`, `arm_left`...)
- [ ] Escala corporal e pivots
- [ ] Estilo de cubos (detalhe vs. bloco grande) e espessura mínima
- [ ] Rotação: no cubo ou no pivot do grupo?
- [ ] UV/textura: resolução, como as faces são mapeadas
- [ ] Animações de transformação: canais e duração

## Próximos modelos (núcleo 2007) — a criar no Blockbench nesse padrão

| Personagem | Modo veículo | Grupo |
|---|---|---|
| Optimus Prime | Caminhão Peterbilt | Autobot |
| Bumblebee | Camaro | Autobot |
| Ironhide | Pickup GMC Topkick | Autobot |
| Ratchet | Ambulância Hummer H2 | Autobot |
| Jazz | Pontiac Solstice | Autobot |
| Megatron | Jato Cybertroniano | Decepticon |
| Starscream | F-22 Raptor | Decepticon |
| Barricade | Saleen S281 (polícia) | Decepticon |
| Bonecrusher | MRAP | Decepticon |
| Blackout | Helicóptero MH-53 | Decepticon |
| Skorponok | Escorpião mecânico | Decepticon |
