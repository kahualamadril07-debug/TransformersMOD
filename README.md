# TransformersMOD 🤖🚗🪐

Mod de Minecraft (1.21.1 + NeoForge) dos Transformers dos filmes do **Michael Bay**:
transformação animada, armas, Energon, Cybertron e naves — modelos feitos no
**Blockbench** (nunca gerados por código), viewer 3D de `.bbmodel` e mod jogável.

## Status: mod estruturado + analisado a partir dos seus 2 modelos ✅
- **Sideswipe GT V12** (Corvette, 42 animações: pode dirigir!) e **Protoforma
  Decepticon** (template, 10 animações) — análise completa em
  [`docs/analise-modelos-referencia.md`](docs/analise-modelos-referencia.md).
- **Erros verificados**: modelos íntegros (textura/UV/animações OK); únicos
  problemas são de compatibilidade — [`docs/ERROS_MODELOS.md`](docs/ERROS_MODELOS.md).
- **Mod jogável** em [`mod/`](mod/README.md): transformar com Shift+clique,
  montar/dirigir, armas de íon, Energon, dimensão Cybertron via Estabilizador.
- **Viewer 3D** em [`viewer/`](viewer/index.html): abre os `.bbmodel` originais
  (cubos + meshes + todas as animações), arraste-e-solte qualquer `.bbmodel`.

## Como rodar
```bash
# Viewer 3D
python3 -m http.server 8000 --bind 0.0.0.0   # abra http://localhost:8000/viewer/
# Mod (JDK 21 + Gradle 8.8)
cd mod && gradle wrapper --gradle-version 8.8 && ./gradlew runClient
```

## Estrutura
```
modelos-referencia/   # seus .bbmodel do Blockbench (fonte da verdade)
tools/                # validar_bbmodel.py · bbmodel_para_geckolib.py (conversor)
docs/                 # análise, erros, guia Blockbench, relatórios
viewer/               # viewer 3D web de .bbmodel
mod/                  # mod Minecraft 1.21.1 NeoForge + GeckoLib
```

## Próximos passos sugeridos
1. Modelar no Blockbench o **modo veículo da Protoforma** (âncoras prontas) e os
   demais do núcleo 2007 ([guia](docs/BLOCKBENCH_GUIA.md) copia o padrão dos seus modelos).
2. Remodelar meshes (ópticas/peitoral) como cubos para aparecerem no jogo.
3. Naves A Arca/Nemesis no Blockbench — regra: nada de modelo gerado por código.
