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
