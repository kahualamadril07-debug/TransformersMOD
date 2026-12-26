# 📥 Modelos de referência — RECEBIDOS ✅ (Sideswipe GT V12 + Protoforma Decepticon)

> Os arquivos chegaram pela branch `main` e foram movidos para esta pasta.
> Nada de modelo novo é gerado por código: novos personagens nascem aqui, no Blockbench.
> Análise: `../docs/analise-modelos-referencia.md` · Erros: `../docs/ERROS_MODELOS.md`

Coloque aqui **dentro desta pasta** os 2 modelos que devo estudar e copiar o jeito de construir.

## Onde colocar

```
modelos-referencia/
├── modelo-01.bbmodel      ← arquivo 1
├── modelo-01.png          ← textura (se for separada)
├── modelo-02.bbmodel      ← arquivo 2
└── modelo-02.png          ← textura (se for separada)
```

Também aceito: `.json` (modelo exportado do Blockbench), `.png/.jpg` de textura, e prints de referência dos filmes renomeados como `ref-*.png`.

## O que vou analisar em cada modelo

Antes de criar qualquer Transformer novo, vou estudar e documentar:

1. **Estrutura de grupos/bones** — nome, hierarquia, pivots e pra que serve cada grupo
2. **Cubos (elements)** — tamanho, posição, rotação, espessura das peças, simetria
3. **Escala e resolução** — `resolution`, proporção robô/veículo, tamanho total
4. **Texturas** — resolução, UV por face, textura embutida ou externa, paleta de cores
5. **Animações** — nome, duração, canais (posição/rotação/escala), keyframes, easing
6. **Padrão de construção** — como o autor monta cabeça, tórax, braços, pernas, rodas/asas, detalhes
7. **Formato** — `generic` / `java_block` / `bedrock` / `geckolib`, versão do Blockbench

Com isso vou gerar o relatório em `docs/analise-modelos-referencia.md` e só depois replicar **o mesmo padrão** nos novos modelos (Impostor... digo, Optimus, Bumblebee, Megatron etc. do Michael Bay).

## ⚠️ Importante

- Não precisa renomear nem organizar nada — pode subir do jeito que está.
- Se o `.bbmodel` tiver a textura embutida, melhor ainda (1 arquivo só).
- Se houver conflito de nome, ex.: `modelo (1).bbmodel`, sem problema, eu organizo depois.
