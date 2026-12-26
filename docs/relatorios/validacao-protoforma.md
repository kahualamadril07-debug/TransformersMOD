# 🔍 Validação — Protoforma Decepticon | Template (`protoforma.bbmodel`)


## Formato e escala

- ✅ **[OK]** format_version=4.10 model_format=free
- ⚠️ **[ALERTA]** Formato `free` — Minecraft/Geckolib exige conversão (bones/cubos). Ver tools/bbmodel_para_geckolib.py
- ✅ **[OK]** Resolução declarada 1024x512
- 📐 Caixa total (só cubos): min=[-33.6019, 0, -13.308] max=[33.6019, 114.8174, 13.2117] tamanho=[67.2, 114.82, 26.52] unidades
- 📐 Altura em blocos (16 un/bloco): 7.18 blocos

## Texturas e UV

- ✅ **[OK]** `proto_decepticon.png` embutida, PNG real 1024x512 (299560 bytes), declarado 1024x512
- ✅ **[OK]** UV fora da textura 1024x512: 0 faces/pontos
- ✅ **[OK]** UV invertido (u2<u1 ou v2<v1): 0
- ✅ **[OK]** Índice de textura inválido: 0

## Elementos (cubos e meshes)

- ✅ **[OK]** 674 elementos = 672 cubos + 2 meshes
- ❌ **[ERRO]** 2 meshes (24 faces) são INCOMPATÍVEIS com Minecraft/Geckolib (só cubos). Ex.: Lente optica E, Lente optica D...
- ✅ **[OK]** Cubos com tamanho <= 0: 0 []
- ⚠️ **[ALERTA]** Cubos com espessura < 0.5 (40 no total — risco de z-fighting no Minecraft): ['Pistao escapular E haste', 'Pistao escapular D haste', 'Pistao pescoco E anel', 'Pistao pescoco E base', 'Pistao pescoco E haste', 'Pistao pescoco E ponta']
- ✅ **[OK]** UUIDs de elemento duplicados: 0
- ✅ **[OK]** Elementos invisíveis: 0

## Grupos / bones

- ✅ **[OK]** 85 grupos, nomes duplicados: []
- ⚠️ **[ALERTA]** 14 nomes com espaço/acentos/caracteres inválidos p/ Geckolib: ['PROTOFORMA • DECEPTICON', 'Cabeça', 'Braço E', 'Antebraço E', 'Mão E', 'Braço D', 'Antebraço D', 'Mão D', 'Coxa E', 'Canela E', 'Pé E', 'Coxa D', 'Canela D', 'Pé D']
- ✅ **[OK]** UUIDs de grupo duplicados: 0

## Outliner (hierarquia)

- ✅ **[OK]** Referências no outliner sem elemento: 0
- ✅ **[OK]** Elementos referenciados 2+ vezes: 0
- ✅ **[OK]** Elementos fora do outliner (órfãos): 0 []

## Animações

- ✅ **[OK]** 10 animações, 7495 keyframes, canais={'position': 291, 'rotation': 7204}
- ✅ **[OK]** Animators apontando p/ grupo inexistente: 0
- ✅ **[OK]** Animators com nome divergente do grupo: 0
- ✅ **[OK]** Keyframes fora de [0, length]: 0
- ✅ **[OK]** Valores de keyframe não-numéricos: 0

## Resultado

- ❌ Erros: **1**
- ⚠️ Alertas: **3**
