# Changelog

Todas as mudanças relevantes deste projeto ficam registradas aqui, no formato de release notes.
As versões seguem o [Semantic Versioning](https://semver.org/lang/pt-BR/): MAJOR.MINOR.PATCH.

## [0.1.0] - 2026-12-08

### Novidades
- Primeira versão: extrai a transcrição de vídeos do YouTube a partir dos links, no seu próprio computador e sem custo.
- Aceita um link, vários links, playlists inteiras ou um arquivo `.txt` com um link por linha.
- Antes de transcrever, consulta a legenda que o YouTube já tem e mostra um resumo dizendo, para cada vídeo, se ela foi feita pelo canal ou é automática do YouTube. A preferência é: feita pelo canal no idioma pedido, depois automática no idioma pedido, depois legenda no idioma original do vídeo (o resumo avisa quando isso acontece).
- Você decide o que fazer com os vídeos que têm legenda: usar a legenda do YouTube (rápido), transcrever com o Whisper (texto com pontuação) ou escolher vídeo a vídeo.
- Vídeos sem nenhuma legenda são transcritos pelo Whisper: o script baixa só o áudio, transcreve e apaga o áudio no fim. Antes, ele mostra quais vídeos são, a duração total e pede confirmação.
- Tempo estimado antes de usar o Whisper (baixar + transcrever). A estimativa aprende com o uso neste computador e, na primeira vez, aproveita a velocidade já medida pelo transcritor-whisper, se ele estiver instalado. No fim, mostra o tempo real ao lado do estimado.
- Uma única pergunta de formato para todos os vídeos: texto (`.txt`), legenda com marcação de tempo (`.srt`) ou os dois.
- Opção `--whisper` para pular a consulta e a pergunta e transcrever todos os vídeos com o Whisper.
- Vídeos que já têm transcrição na pasta de resultados são pulados. Para fazer de novo, use `--refazer`.
- Se um vídeo der erro, os outros continuam, e o resumo final mostra o que falhou e por quê.
