# 📸 Comparação com referências — imagens e modelos 3D de fãs

Método (pedido do usuário): **antes de criar/ajustar cada modelo, comparar com
imagens dos filmes e modelos 3D de fãs/brinquedos**, listar cada erro e corrigir.
Referências salvas em `docs/referencias/` (veja o viewer/modelos ao lado delas):

| Arquivo | Fonte |
|---|---|
| `optimus-caminhao-frente-peterbilt379.jpg` | Peterbilt 379 stunt truck do filme (Barrett-Jackson) |
| `optimus-caminhao-lateral-peterbilt379.jpg` | idem, vista lateral |
| `bumblebee-modelo-robo.jpg` | Modelo 3D de fã (Classics Camaro Bumblebee, TFSOURCE) |
| `megatron-fanart-robo.jpg` | Fan art do Megatron ROTF (Kiron/@SUBAKEYE) |
| `starscream-modelo-robo.jpg` | Modelo 3D de fã (Starscream 2007 em embalagem) |

A construção continua baseada nos 2 modelos do usuário
(`modelos-referencia/`: Sideswipe GT + Protoforma) — as referências entram
pra corrigir **proporção, silhueta e acessórios** de cada personagem.

## Optimus Prime
**Referência mostra:** capô longo e baixo; grade cromada enorme com barras verticais;
para-choque cromado gigante; viseira sobre o para-brisa com **5 luzinhas**;
chaminés de escape cromadas mais altas que a cabine; tanques cilíndricos;
**modo veículo = só o cavalo (trator), sem carreta**.
**Meus erros:** tinha incluído uma carreta-baú enorme (não existe no filme);
capô curto/alto; chaminés baixas; antenas longas da Protoforma (ele tem antenas
curtas varridas e placa facial); peito sem para-brisa/faróis do caminhão.
**Correção aplicada:** removida a carreta → quinta-roda + para-lamas + 2 eixos
traseiros em tandem; capô alongado e mais baixo; para-choque maior; viseira com
5 marcadores; chaminés estendidas; antenas da Protoforma removidas e trocadas por
antenas curtas; placa facial; para-brisa duplo e faróis no peito; segunda
lâmina Energon (ROTF usa duas).
**Pendente v2:** pintar as chamas azuis/vermelhas na textura (UV a UV no Blockbench).

## Bumblebee
**Referência mostra:** peito = frente do Camaro com capô de listras pretas convergentes,
faróis nos cantos do peito; portas como asas nas costas **com janelas**; rodas nos
braços/pernas externas; cabeça pequena com chifrinhos varridos pra trás e máscara.
**Meus erros:** antenas longas da Protoforma (erradas); capacete alto em bloco;
peito liso sem faróis/listras extras; teto do Camaro alto e quadrado.
**Correção aplicada:** antenas removidas → chifrinhos varridos; máscara de batalha;
faróis no peito; listras duplas no capô; teto rebaixado e deck fastback inclinado.
**Pendente v2:** janelas das portas-asa e pintura das listras na textura.

## Megatron
**Referência mostra:** Fusion Cannon **enorme no braço direito**, cano longo
passando da mão com anéis/bobinas segmentadas; 3 lâminas angulares num ombro;
arma de garra (três dedos) no outro braço; garra nos pés; cabeça com coroa pontuda.
**Meus erros:** canhão no braço **esquerdo** e curto; ombros lisos; pés sem garras;
(e o validador pegou um erro meu novo: 3 cubos das lâminas com `from > to` — corrigido).
**Correção aplicada:** canhão movido pro braço direito (lado E/+X), alongado com
4 bobinas + boca; 3 lâminas angulares no ombro esquerdo; 3 dedos-garra por pé;
no modo veículo, lagartas laterais (o Megatron ROTF é um tanque/jato híbrido).
**Pendente v2:** postura curvada do ROTF (exige rotacionar o Tronco de propósito
no Blockbench e refazer keyframes de pose).

## Starscream
**Referência mostra:** cone nasal longo descendo pelo peito **até a pelve**;
asas enormes varridas que cobrem as costas; lemes duplos nas pernas; cabeça com
coroa; braços finos com Null-Rays; cor bege-acinzentada com detalhes vermelhos.
**Meus erros:** cone nasal curto, só no peito; antenas da Protoforma.
**Correção aplicada:** cone estendido com ponta até a altura da pelve; antenas
removidas (moicano mantido); no modo F-22 o bico já vinha em 3 estágios.
**Pendente v2:** marcações vermelhas das asas e manchas de sujeira na textura.

## Naves (Arca/Nemesis)
v1 de silhueta (casco/ponte/motores/torres) — **passada de referência pendente**:
próxima rodada busca imagens das naves nos filmes (Arca em ROTF/DOTM, Nemesis)
e aplica o mesmo processo (comparar → listar erros → corrigir cubo a cubo).

## Processo daqui pra frente (nesta ordem, sempre)
1. Buscar imagens do filme + modelo 3D de fã/brinquedo do personagem.
2. Salvar em `docs/referencias/` e anotar nesta tabela o que a referência mostra.
3. Ajustar cubos/proporções/acessórios em `tools/criar_models_blockbench.py`.
4. Rodar `tools/validar_bbmodel.py` (pega cubo invertido, UV fora, mesh) e corrigir.
5. Reconverter (`tools/bbmodel_para_geckolib.py`) e conferir no viewer 3D.

## Rodada v2 — modelos refeitos do zero (2026-12-26)
Após as prints do viewer, os 6 modelos criados por mim (Optimus, Bumblebee, Megatron,
Starscream, Arca, Nemesis) foram **refeitos do zero** por `tools/criar_models_v2.py`:
nada de clonar a forma da Protoforma. Os modelos do usuário (Sideswipe/Protoforma)
foram usados só como **estilo de modelagem** (hierarquia `<Char>_Master →
Modo_Robo/Modo_Veiculo`, juntas com pivot, camadas endo+blindagem, rotação nos cubos)
e **estilo de textura** (1024×512 pintada por material, com a paleta do filme de cada
personagem). Sideswipe e Protoforma não foram alterados.

**Erros achados nas prints (várias direções) e corrigidos:**
- Modo veículo aparecendo junto do robô na pose neutra → animações novas escondem
  `Modo_Veiculo`/`Modo_Robo` com escala 0.0001 (como no Sideswipe); a conversão
  (11/12) dobra os membros e alterna a visibilidade.
- Textura "borrão" monocromática (recolorir por matiz) → textura pintada por material:
  Optimus vermelho/azul/cromo com chamas, Bee amarelo/preto com listras, Megatron
  cinza/prata com ferrugem pontual, Starscream bege/vermelho.
- Optimus: peitorais tampavam o para-brisa do peito → peitorais baixaram, grade
  cresceu e avançou, para-choque afinou; espadas Energon inclinadas pra frente.
- Megatron: marrom demais → cinza/prata dominante, ferrugem só em detalhes.
- Starscream: asas horizontais → erguidas em "V" atrás dos ombros (como no ROTF).
- Rodas: cubo central menor (menos "quadrado").
- Naves: Arca clara (faixa vermelha, janelas acesas, brilho dos motores) e Nemesis
  angular roxa legível — antes eram "caixas pretas" no viewer.

**Prints:** `docs/previews/<modelo>.png` (robô: iso/frente/lado/costas/cima;
veículo: iso/frente/lado), geradas por `tools/render_preview.py` a partir dos
`.bbmodel` — confira também no viewer 3D.

## ⭐ Regra permanente — "modelar"
Quando o usuário escrever **"modelar"**, sempre:
1. Gerar prints de **várias direções** dos modelos (viewer e/ou
   `tools/render_preview.py` → `docs/previews/`).
2. Comparar direção por direção com **imagens dos filmes + modelos 3D de fãs**.
3. Refaçar **todos os erros** (modo robô, modo veículo, naves) e repetir até
   ficarem parecidos com os dos filmes.
4. Revalidar (`validar_bbmodel.py`), reconverter pro mod e conferir de novo.

## Rodada v3 — bug do viewer (malhas) + posturas/detalhes (2026-12-26)
**Bug:** no viewer, o peitoral do Sideswipe aparecia no chão. Causa: os vértices de
malha (mesh) do `.bbmodel` são **relativos à origem do elemento**, mas o viewer os
tratava como absolutos e subtraía a origem do grupo outra vez (`Peitoral GT` caía
~83 unidades). Corrigido em `viewer/viewer.js` (somar a origem do elemento antes da
rotação). Cubos não são afetados; no jogo as malhas são ignoradas (limitação conhecida).

**Modelos:** nova passada de densidade + postura nos 6 modelos do gerador
(`tools/criar_models_v2.py`), nas prints multi-ângulo (`docs/previews/`):
- Postura (rotação-base dos grupos + soma nos keyframes, como no Blockbench):
  braços em "A", cotovelos dobrados, stance das pernas, cabeça inclinada;
  Megatron corcundado (tronco −7°), Starscream ereto/arrogante, Bee compacta.
- Detalhes estilo Sideswipe/Protoforma: discos de cotovelo/joelho, vents de
  antebraço/ombreira, pistões de panturrilha/abdomen, polegar, turbinas e
  segmentos nas costas, costura do peito; anéis de chaminé e barras da grade
  (Optimus), espelhos/escapamentos (Bee), barbatanas do canhão (Megatron),
  ventiladores das asas e pods de mísseis (Starscream); torres dorsais, fileiras
  de janelas e anéis de motor nas naves.
- Contagens v3: Optimus 249, Bumblebee 207, Megatron 233, Starscream 195 cubos;
  Arca 51, Nemesis 58. Validador: 0 erros; reconvertidos pro mod.

## Rodada v4 — comparação quantitativa com as referências (2026-12-26)
Prints das referências COM malhas em `docs/previews/Sideswipe-ref.png` e
`Protoforma-ref.png` (renderizador agora desenha meshes — antes só cubos).

| Modelo | cubos | % rotacionados | profundidade |
|---|---|---|---|
| Sideswipe (ref) | 1508 + 64 meshes | 77% | 8 |
| Protoforma (ref) | 672 + 2 meshes | 92% | 8 |
| Optimus v3 → v4 | 249 → **361** | 14% → **43%** | 6 |
| Bumblebee v3 → v4 | 207 → **319** | 21% → **52%** | 6 |
| Megatron v3 → v4 | 233 → **344** | 26% → **52%** | 6 |
| Starscream v3 → v4 | 195 → **305** | 30% → **57%** | 6 |
| Arca / Nemesis v4 | 59 / 67 | — | 3 |

O que faltava (visto nas prints das refs) e foi adicionado nos 4 robôs:
placas segmentadas e **inclinadas** em peito/coxas/canelas/antebraços/bíceps
(com sulcos escuros entre elas), ombreira em 3 abas inclinadas, dedos em
2 segmentos terminando em garra prateada, polegar em garra, garras nos pés,
esporão de calcanhar, pistões de tornozelo/panturrilha/coxa/bíceps/cotovelo/
espinha/queixo, costelas do abdomen, gola, saia de pelve, barbatanas de coroa,
antenas, bochechas, placas segmentadas nas costas. Naves: placas de casco
inclinadas, mastros, placas de proa. Validador: 0 erros; reconvertidos.

**Sideswipe no viewer:** a simulação numérica da matemática do viewer (cadeia
GT_Master→…→Carroceria D + `01_Repouso` @0s) coloca o `Peitoral GT • D` em
Y 78,1–89,5 (altura do tronco) com a correção de malhas já aplicada — ou seja,
o modelo e o código estão certos; o que restava era **cache do navegador**
(módulo/JSON antigos). Viewer agora usa `fetch(..., {cache:'no-store'})` +
`viewer.js?v=4` + selo "viewer v4" no status pra confirmar a versão carregada.

## Rodada v5–v7 — só Optimus, até o padrão das referências (2026-12-26)
Pedido: um de cada vez, começando pelo Optimus; comparar com Sideswipe/Protoforma
(prints em `docs/previews/Sideswipe-ref.png` / `Protoforma-ref.png`) e com o filme
(Peterbilt 379 em `docs/referencias/optimus-caminhao-*.jpg`), sem parar até o
mesmo jeito de modelagem. Resultado (só `modelos-blockbench/optimus-prime.bbmodel`):
- **361 → 676 cubos**; rotacionados 43% → **60%** (refs: 77%/92% — técnica igual,
  densidade próxima; resto é textura/proporção, ver abaixo).
- Robô: capô fatiado ao redor da grade, **barras verticais 3D escuras na grade**
  (moldura escura), rebites do para-choque, luzes do visor, ombreira/bíceps/porta
  do antebraço em grade de placas, canela/coxa em grade xadrez vermelho/azul,
  laterais externas segmentadas, guarda da roda, abdômen fatiado, mochila com
  **tanques de ar cromados** + anéis nas chaminés, cabos em cadeia
  (pescoço/cintura/cotovelo/joelho), elmo segmentado com antenas em 2 trechos.
- Caminhão (filme): grade de barras, rebites no para-choque cromado, faróis
  duplos, capô com placas no topo + vinco central, para-lamas fatiados,
  tanque de ar cromado ao lado da cabine, anéis do tanque, porta e leito
  dormitório em placas, degrau duplo, espelhos com braço.
- Observação: os prints amostram só o pixel central de cada face, por isso a
  textura parece chapada neles; o pintor já gera gradiente+ruído+arranhões+
  contorno de painel (visível no viewer/jogo). Validador 0 erros; reconvertido.

## Rodada v8 — inspeção de perto no Optimus (2026-12-26)
Zoom frente/peito (prints grandes + comparação com zoom do Sideswipe) achou:
cabeça afundada atrás da barra do para-brisa, espadas penduradas como bengalas,
pernas xadrez vermelho/azul regular demais, para-brisas chapados. Correções:
- Espadas Energon projetadas pra frente a partir do punho (58°, como no ROTF).
- Placa facial sobreposta + olhos maiores + queixo; gola cromada ligando
  pescoço–torso; moldura do para-brisa fina e 1 unidade mais baixa.
- Para-brisas com moldura vermelha (faixa inferior + colunas) e reflexo diagonal.
- Pernas: vermelho vira acento raro (1 em 4/3) sobre azul-escuro; centro da
  saia da pelve cromado. Optimus: **691 cubos**, validador 0 erros, reconvertido.

## Rodada v9 — Optimus refeito olhando as figuras Threezero DLX (2026-12-26)
Imagens do usuário salvas em `docs/referencias/optimus-threezero-dlx-1..4.png`.
O que as figuras mostram e foi aplicado no Optimus (691 → **720 cubos**):
- **Pose heroica**: stance aberto (coxas ±10°), antebraço E levantado em guarda
  (punho vazio pra frente), braço D com a lâmina Energon projetada, tronco/pelve
  torcidos em contraposto, cabeça virada de leve.
- **Dourado nas juntas**: discos + hastes "ouro" nos joelhos e cotovelos.
- Peito: painéis do capô em **V** envolvendo a grade por baixo; janelas em
  **losango** nos cantos superiores; porta do caminhão maior na ombreira.
- Faixa de chama diagonal no antebraço, faixa vermelha segmentada na borda
  externa da canela, dedos dos pés longos/achatados/abertos em leque,
  guarda de queixo prateada.
- Espada do braço levantado **recolhida dentro do antebraço** (170°), como nas
  figuras; a outra projetada pra frente (58°).

## Rodada v10 — "tá horrível de feio": limpeza visual do Optimus (2026-12-26)
Inspeção de perto (frente/iso/cabeça grandes) e reconstrução dos pontos feios:
- Cabeça: removido o clutter de elmo das rodadas anteriores (placas sobrepostas,
  antena genérica, crista duplicada, reflexos listrados do para-brisa); crista
  central azul maior, asas do elmo varridas pra trás, antenas para trás.
- Chaminés afinadas (3,6) com bocas menores (4,8) — não são mais blocos cinza
  maiores que a cabeça.
- Guarda do braço E refeita: ombro com giro Y −28° mostra a porta vermelha do
  antebraço pra frente (sem o bloco preto no peito); espada E recolhida (180°).
- Lâmina D fina (1,2×24×4) em vez da prancha branca.
- Pés: cobertura azul-escura no topo + sola preta (fim do "pé de palhaço" vermelho).
- Vinco cromado central na canela e faixa cromada sob a grade.
- Cores aprofundadas: vermelho (146,38,34), azul (32,62,138).
- Stance mais aberto (±12°) com canelas a ∓7°.
Resultado: 714 cubos, validador 0 erros, reconvertido.

## Rodada v11 — "parece com o meu estilo artístico?" (resposta honesta: não parecia)
Comparando viewer do Optimus vs viewer do Sideswipe do usuário lado a lado:
1. **Textura** (o maior sinal do estilo dele): pintura limpa com gradiente suave,
   linhas de painel e rebites vs meu ruído de areia. Pintor refeito: gradiente
   1.12→0.84, ruído //16→//90 quase invisível, arranhões //14→//26, contorno
   duplo de painel + brilho no topo + sombra embaixo + rebites nos cantos.
2. **Placas**: fragmentos diagonais varridos (slash plates escuros em canela/coxa,
   fragmentos no capô) quebrando os retângulos retos.
3. **Pose**: de guarda de brinquedo para repouso natural (ombro E 12/-16/10,
   cotovelo 38°) — braços soltos como no `01_Repouso` dele.
4. **Paleta**: vermelho concentrado em acentos (coluna externa da canela);
   resto azul-escuro/preto/prata contidos. Lateral do pé escura.
5. Cabeça: crista menor e inclinada (−24°), asas do elmo menores/varridas.
Resultado: 724 cubos, validador 0 erros, reconvertido. Prints do renderizador
amostram o centro da face (textura nova só aparece completa no viewer/jogo).

## Modelo 3D baixado comparado: sentinel_01 (GLB) vs nosso Optimus (2026-12-26)
Baixado do GitHub `okechukwudaniel000-debug/OPTIMUS-PRIME` (visualizador Three.js;
modelo em `public/model/sentinel_01/`, 5 partes .bin = 1 GLB de 37.750.000 bytes).
Renderizado com renderizador próprio (parse do GLB + nós TRS + materiais/texturas):
prints em `docs/previews/optimus-download-sentinel01.png` (iso/frente/lado/costas
— o GLB está em **modo caminhão**, pose fixa, sem animações no arquivo).

| | Baixado (sentinel_01) | Nosso Optimus v12 | Sideswipe (ref. usuário) |
|---|---|---|---|
| Peças | 542 meshes | 759 cubos | 1508 cubos + 64 meshes |
| Triângulos | ~173.000 | ~4.554 | (cubos+malhas) |
| Nós/grupos | 639 juntas | 28 grupos | 162 grupos |
| Materiais/texturas | 17 mats, 23 texturas PBR | ~12 mats, 1 textura 1024×512 | 1 textura 1024×512 |
| Modos | caminhão (pose fixa) | robô + caminhão | robô + carro |
| Animações | nenhuma no arquivo (kinematics externo) | 8 | 42 |

Construção deles: cilindros reais (rodas com calota/porcas, tanques redondos),
barras da grade como geometria, viseira cromada com 5 luzes físicas, limpadores
no para-brisa, espelhos em braço, degraus, faixas nas chaminés, emblemas.
Proporção: capô ≈42% do comprimento total (8,84 m × 4,25 m × 2,88 m); o nosso é
mais "super-deformed" (capô curto, cabine alta) pelo formato de mod Minecraft.

Aplicado no nosso (v12, +35 cubos no caminhão): para-choque fatiado em seções
com luzes + divisor central, emblema vermelho na grade, barra horizontal da
grade, respiros/louvers laterais do capô, faixas nos tanques de ar e nas
chaminés do caminhão, abas laterais da viseira, vidro dos espelhos, pisada
escura dos degraus, tampa do tanque. (O GLB em si NÃO foi versionado — 38 MB
de modelo de terceiro; fica só a folha de prints e este relatório.)

## Rodada v13 — crítica priorizada do usuário (2026-12-26)
1. **Portas dos ombros**: abaixadas (y95,5→94,5 / porta grande 93→91,5), ângulo
   −18°→−8° e −14°→−6° (aba externa sx*23→22,2), pose com Z 13/−11→7/−8 —
   não passam mais do topo da cabeça nem abrem para os lados.
2. **Pernas/cintura maciças**: carenagem cromada frontal na coxa (13×20) + lateral
   (22 de altura), frente larga da canela (12,5) + envolturas laterais, panturrilha
   larga (11×20), fechamento lateral da pelve e laterais da cintura — sem vãos.
3. **Cor/contraste**: blocos grandes azul (laterais do peito/canela), vermelho
   (peito/portas) e cromado (carenagens/grille); grafite escuro nas juntas,
   anéis de joelho e fundos de contorno; branco/prata só na lataria.
4. **Contornos**: fundos escuros maiores atrás das placas grandes (halo grafite
   em porta do ombro, carenagem da coxa, frente da canela) + contorno da textura
   0,42/0,70 (antes 0,55/0,78).
5. **Densidade de UV padronizada**: rect mínimo 6px→3px e escada de ppu fina
   (2,4→0,8 em 7 passos) — faces pequenas não ganham mais 5–10× pixels/unidade.
6. **Rodas mantidas** (canela/antebraço, estilo Sideswipe ROTF) com garfos
   reforçados (2 hastes + calota cromada por roda) e suportes laterais de tornozelo.
Resultado: 802 cubos, validador 0 erros, reconvertido.

## Rodada v14 — upgrade usando o Sideswipe como referência de qualidade (2026-12-26)
Cópia de trabalho: original v13 preservado em `docs/backups/optimus-prime-v13.bbmodel`
(e no commit `7facd3c`). Grupos/pivôs/hierarquia intactos (28 grupos); peças novas
sempre no grupo da parte. Estágios com render antes/depois:
1. **Pernas/pelve/pés**: removidas as barras diagonais pretas (Slash_Canela/Coxa);
   pistões cromados frontais na canela e na coxa, mola zigzag na panturrilha,
   eixo do quadril aparente (disco+calota), codpiece maior, placa traseira da
   pelve, sola maior (12,5×23), plataforma dos dedos, bloco do calcanhar e eixo
   do tornozelo com anel grafite.
2. **Tronco**: removido o fragmento diagonal torto do peito; capô em V suave e
   simétrico (−5°), capô segmentado alinhado; trilhos cromados superior/inferior
   da grade + emblema losango; V suave sob a grade. Janelas mantidas simétricas.
3. **Braços/mãos**: eixos aparentes de ombro, cotovelo e joelho (grafite+cromado),
   porta do antebraço em 2ª camada, pistão traseiro do antebraço, placas nos nós
   dos dedos e pistão do polegar. Dedos articulados mantidos.
4. **Cabeça**: placa da testa angulada, máscara central cromada, 3 respiros no
   queixo, bochechas maiores anguladas, olhos azuis sobrepostos maiores e calotas
   de orelha. Crista/antenas do v10 mantidos.
5. **Textura**: vermelho (164,44,36) e azul (38,78,162) mais vivos; parafusos
   discretos (45%); prata/grafite separando placas; densidade padronizada (v13).
Testes: validador 0 erros; conversor 28 bones/866 cubos/8 animações
(01_Pose_Neutra, 02_Repouso, 03_Ataque, 04_Caminhada, 11_Conversao_Veiculo,
12_Retorno_Robo, 13_Modo_Veiculo, 14_Rodagem); conversão confere escala
Modo_Robo 1→0.0001 @1,45s e Modo_Veiculo 0.0001→1 @1,75s; folha robô+veículo
renderizada sem peças soltas. Resultado: **866 cubos**.

## Rodada v15 — perfil e costas (2026-12-26)
Comparativo antes/depois: `docs/previews/optimus-v15-comparacao.png`
(frente/perfil/costas/3-4). Backup do v14 em `docs/backups/optimus-prime-v14.bbmodel`.
1. **Canelas**: removidas as 3 listras verticais (Pistao_Canela_Frontal_*,
   Vinco_Canela_*, Segmento_Canela_*). Nova carenagem em camadas: fundo grafite +
   4 placas azuis (2 andares × 2 lados) com recorte horizontal e vinco central;
   pistão cromado recuado visível no vinco/recorte.
2. **Coxas**: removidas a grade plana frontal (Placa_Coxa_Vermelha/Segmento_Coxa_*
   /Carenagem_Coxa/Pistao_Coxa_Frontal_*) → 3 placas vermelhas com volume
   (superior/inferior anguladas, faixa grafite + pistão ao meio) + chanfros azuis.
   Lateral: removida a chapa cinza única (Carenagem_Coxa_Externa/Segmento_*Externa)
   → 3 placas menores com 2 pistões cromados + bloco de mecanismo aparente nos vão.
3. **Juntas redondas**: blocos quadrados removidos (Disco_Cotovelo/Joelho,
   Eixo_Ombro/Cotovelo/Joelho/Tornozelo/Quadril v14) → eixos oitavados
   (2 cubos, 1 a 45°) com aro prata, calota cromada e parafuso central em
   ombro, cotovelo, joelho, tornozelo e quadril — padrão do Sideswipe.
4. **Pés**: removidos Pe/Bico/Calcanhar/Dedo_Pe_Centro/Plataforma/Bloco antigos →
   sola maior (13,5×27), calcanhar maior separado, meio-pé e ponta (dedos) separada
   com vão sobre a sola + borda cromada; tira do tornozelo.
5. **Costas**: Placa_Costas fina (2,4), todas as placas recuadas em profundidade,
   camadas escalonadas Sup/Meio/Inf em profundidades distintas; escapamentos
   (Chamine/Boca/Base/Anéis) deslocados para dentro (−1,8 x) e para a frente
   (−2,0 z) com 3 suportes por lado ligando ao tronco + faixa escura.
6. **Lâmina**: Lamina_Energon_*/Ponta_* reposicionadas dentro do antebraço/punho
   (recolhida na pose neutra/repouso/caminhada/conversão); 03_Ataque ganhou
   keyframes de Mão_E/Mão_D que giram a mão e projetam a lâmina só no combate
   (provado em render com as rotações do pico do ataque).
Grupos/pivôs intactos (28 grupos); validador 0 erros; conversor 28 bones/908 cubos/
8 animações (conversão e ataque conferidos). Resultado: **908 cubos**.

## Rodada v16 — limpeza de peças internas (2026-12-26)
Usuário: "parece que não muda e tem um monte de peça dentro uma das outras".
Verificado: servidor do viewer serve o arquivo atual do disco (contagem confere);
orientado Ctrl+Shift+R. Limpeza interna (detail17): removidas 16 camadas
superseded escondidas sob as carenagens novas — Chamas_Canela_* (estava coplanar
com Fundo_Canela = z-fighting), Frente_Canela_Larga_*, Sulco_Canela_*,
Guarda_Canela_Superior/Inferior_*, Placa_Canela_*, Sulco_Coxa_*, Pistao_Coxa_*.
Ventilacao_Costas recuada 0,5: sai do plano da Camada_Costas_Meio (z-fighting) e
encosta na Placa_Costas_Fina. Mantidas de propósito as placas-ponte que sustentam
as camadas externas (Placa_Coxa/Superior/Inferior, Placa_Antebraco/Sulco,
Aba_Ombreira) — removê-las deixaria carenagens flutuando. Renders frente/perfil/
costas/3-4 conferidos: visual inalterado, sem buracos. 908 → **892 cubos**;
validador 0 erros; conversor 28 bones/892 cubos/8 animações.

## Rodada v17 — silhueta menos quadrada (2026-12-26)
Comparativo v16×v17 (frente/3-4): `docs/previews/optimus-v17-silhueta.png`.
Backup do v16 em `docs/backups/optimus-prime-v16.bbmodel`.
- Massa do tronco estreitada: Peito_Principal 33→30, Abdomen 25→23 (cintura marcada).
- Peito: chanfros diagonais a 40° nos cantos superiores; abas sob o peito a 26°
  convergindo p/ a cintura (trapézio); blocos laterais do peito girados a 28°;
  gola dupla angulada.
- Ombro: queda lateral (placa superior −13°, aba externa −30°, porta −10° de inclinação).
- Quadril: asa do quadril a −26° (larga em cima caindo p/ a cintura); face interna
  da coxa inclinada afunilando p/ o joelho.
- Antebraço afunilado no punho (chanfros interno/externo); canela com cunha maior
  nas carenagens + afunilamento no tornozelo; ponta do pé aberta 7°.
Grupos/pivôs/animações intactos; validador 0 erros; conversor conferido. **914 cubos**.
