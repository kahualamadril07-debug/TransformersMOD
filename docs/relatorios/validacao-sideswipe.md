# 🔍 Validação — Sideswipe GT | V12 (`Sideswipe-GT-V12.bbmodel`)


## Formato e escala

- ✅ **[OK]** format_version=4.10 model_format=free
- ⚠️ **[ALERTA]** Formato `free` — Minecraft/Geckolib exige conversão (bones/cubos). Ver tools/bbmodel_para_geckolib.py
- ✅ **[OK]** Resolução declarada 1024x512
- 📐 Caixa total (só cubos): min=[-39.64559, 0, -14.95] max=[39.64559, 104.04419, 23.02109] tamanho=[79.29, 104.04, 37.97] unidades
- 📐 Altura em blocos (16 un/bloco): 6.5 blocos

## Texturas e UV

- ✅ **[OK]** `prata.png` embutida, PNG real 1024x512 (116440 bytes), declarado 1024x512
- ✅ **[OK]** UV fora da textura 1024x512: 0 faces/pontos
- ✅ **[OK]** UV invertido (u2<u1 ou v2<v1): 0
- ✅ **[OK]** Índice de textura inválido: 0

## Elementos (cubos e meshes)

- ✅ **[OK]** 1572 elementos = 1508 cubos + 64 meshes
- ❌ **[ERRO]** 64 meshes (3308 faces) são INCOMPATÍVEIS com Minecraft/Geckolib (só cubos). Ex.: Peitoral GT • D, Contorno da lanterna D, Crista D, Peitoral GT • E, Contorno da lanterna E, Crista E, Óptica esculpida E, Óptica esculpida D...
- ✅ **[OK]** Cubos com tamanho <= 0: 0 []
- ⚠️ **[ALERTA]** Cubos com espessura < 0.5 (796 no total — risco de z-fighting no Minecraft): ['Anel cervical', 'Anel cervical', 'Anel cervical', 'Anel cervical', 'Grelha', 'Grelha']
- ✅ **[OK]** UUIDs de elemento duplicados: 0
- ✅ **[OK]** Elementos invisíveis: 0

## Grupos / bones

- ✅ **[OK]** 162 grupos, nomes duplicados: []
- ⚠️ **[ALERTA]** 24 nomes com espaço/acentos/caracteres inválidos p/ Geckolib: ['SIDESWIPE • ROTF', 'Carroceria D', 'Carroceria E', 'Cabeça', 'Braço D', 'Antebraço D', 'Mão D', 'Braço E', 'Antebraço E', 'Mão E', 'Coxa D', 'Canela D', 'Patim D', 'Coxa E', 'Canela E', 'Patim E', 'Roda E', 'Roda D', 'Porta • E', 'Janela_Porta • E', 'Porta • D', 'Janela_Porta • D', 'Ponte_capô_E', 'Ponte_capô_D']
- ✅ **[OK]** UUIDs de grupo duplicados: 0

## Outliner (hierarquia)

- ✅ **[OK]** Referências no outliner sem elemento: 0
- ✅ **[OK]** Elementos referenciados 2+ vezes: 0
- ✅ **[OK]** Elementos fora do outliner (órfãos): 0 []

## Animações

- ✅ **[OK]** 42 animações, 56231 keyframes, canais={'scale': 15181, 'rotation': 22647, 'position': 18403}
- ✅ **[OK]** Animators apontando p/ grupo inexistente: 0
- ✅ **[OK]** Animators com nome divergente do grupo: 0
- ✅ **[OK]** Keyframes fora de [0, length]: 0
- ✅ **[OK]** Valores de keyframe não-numéricos: 0

## Resultado

- ❌ Erros: **1**
- ⚠️ Alertas: **3**
