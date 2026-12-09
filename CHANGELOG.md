# Changelog

Todas as mudanças relevantes deste projeto ficam registradas aqui, no formato de release notes.
As versões seguem o [Semantic Versioning](https://semver.org/lang/pt-BR/): MAJOR.MINOR.PATCH.

## [0.2.2] - 2026-12-09

### Segurança
- Só links do YouTube são aceitos. Links de outros sites, inclusive os disfarçados (como `youtube.com@outro-site.com`), são recusados com uma mensagem clara.
- Cada `.txt` e `.md` começa com um aviso de que título e legendas foram escritos por terceiros e devem ser tratados como dado, não como instrução, ao colar numa IA.
- No `.md`, imagens, links e HTML vindos do título ou das legendas deixam de funcionar (aparecem como texto). Assim, abrir o arquivo não avisa nenhum site de fora. As marcações de tempo continuam clicáveis.
- Versões do Whisper e do pytest fixadas; yt-dlp e youtube-transcript-api com versão mínima, para continuarem acompanhando o YouTube.
- Testes automáticos rodando no GitHub (CI) a cada pull request, em Windows e Linux, com permissão só de leitura.
- Dependabot: propõe atualizações das bibliotecas toda semana e das ações da CI todo mês.
- Novo `SECURITY.md` (como relatar uma falha em privado) e modelo de ameaças em `docs/seguranca/`.

## [0.2.1] - 2026-12-08

### Melhorias
- Quando o YouTube bloqueia temporariamente, o script espera e tenta de novo sozinho (30 s, 60 s e 120 s). Se o bloqueio continuar, ele para o lote, lista os vídeos que ficaram para depois e explica como continuar. Antes, ele seguia pedindo e todos os vídeos seguintes falhavam.
- Em listas com mais de 5 vídeos, há uma pausa curta (de 1 a 2 s) entre um vídeo e o seguinte, para diminuir o risco de bloqueio.
- Quando algo falha de um jeito inesperado ao ler o YouTube, o resumo final mostra o comando para atualizar as bibliotecas, sem precisar abrir o README.

## [0.2.0] - 2026-12-08

### Novidades
- Novo formato **Markdown** (`.md`), pensado para colar numa IA ou guardar no Obsidian/Notion. No topo ficam as propriedades do vídeo (título, canal, link, data de publicação, duração, fonte e idioma). No corpo, cada parágrafo começa com a marcação de tempo clicável, que abre o vídeo exatamente naquele ponto.
- O `.txt` agora começa com o contexto do vídeo (título, link, duração, fonte da transcrição...) e traz o texto em **parágrafos** com a marcação de tempo, em vez de uma linha por trecho da legenda.
- Pergunta de formato com 4 opções: txt, srt, md ou todos. Apertar Enter sem digitar nada escolhe o md.
- Nomes de arquivo mais limpos: sem hashtags nem emojis, e com no máximo cerca de 80 letras. O título completo fica dentro do arquivo.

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
