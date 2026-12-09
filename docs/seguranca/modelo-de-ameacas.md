# Modelo de ameaças

Revisão de segurança feita em 09/12/2026, na versão 0.2.1, que resultou na versão 0.2.2. Ela seguiu o que foi aprendido na revisão do [transcritor-whisper-ptBR-plus](https://github.com/poliveiram/transcritor-whisper-ptBR-plus) e acrescentou o que é próprio deste projeto: acesso à internet e conteúdo escrito por desconhecidos.

**Rever:** a cada nova integração (por exemplo, usar cookies ou uma conta do YouTube, ou enviar algo para outro serviço), antes de aceitar contribuições de outras pessoas e, no mínimo, uma vez por ano.

## O que o projeto protege

| Ativo | Onde fica | Por que importa |
|---|---|---|
| O computador de quem usa | Onde o script e as bibliotecas rodam | Uma biblioteca comprometida teria acesso aos arquivos e ao resto da máquina |
| Transcrições e listas de links | Na pasta `youtube-transcripts` e onde a pessoa guardar as listas | Mostram os interesses e os estudos de quem usa |
| O código do repositório | GitHub, repositório público | Quem instala confia que o código não foi adulterado |
| A conta do GitHub | GitHub | Controla o repositório, as releases e as configurações |

## Fronteiras de confiança

1. **Pacotes do PyPI** (Whisper, yt-dlp, youtube-transcript-api, pytest e as bibliotecas de que eles dependem), instalados com `pip`.
2. **O YouTube**: lista de vídeos, legendas e áudio vêm da internet.
3. **O conteúdo dos vídeos** (título, nome do canal e legendas), escrito por desconhecidos e colado depois em IAs.
4. **Os links** que a pessoa passa ao script, inclusive em listas recebidas de outras pessoas.
5. **O modelo do Whisper**, baixado da internet na primeira vez com cada modelo.
6. **As ações de terceiros da CI** (GitHub Actions).
7. **Pull requests** de quem não é o mantenedor (hoje não há outros colaboradores).

## Ameaças e controles

| Ameaça | Controle | Situação |
|---|---|---|
| Uma versão nova e comprometida do Whisper ou do pytest entra na próxima instalação | Versões fixadas (`==`) no `requirements.txt`; Dependabot propõe as atualizações, testadas pela CI antes do merge | Controlado (0.2.2) |
| Uma versão nova e comprometida do yt-dlp ou do youtube-transcript-api entra na instalação ou no `pip install -U` sugerido pelo script | Versão mínima (`>=`) no `requirements.txt`; Dependabot semanal sobe o mínimo num pull request testado pela CI; alertas de segurança do Dependabot e atualizações de segurança automáticas (ativados em 09/12/2026) | Risco aceito (ver abaixo) |
| Uma biblioteca **indireta** (como o torch) é comprometida | Nenhum controle específico: só as dependências diretas estão controladas | Risco aceito (ver abaixo) |
| Um link de outro site (numa lista recebida ou encurtado) faz o script baixar um arquivo qualquer e entregá-lo ao ffmpeg e ao Whisper | Só endereços do YouTube são aceitos (`youtube.com`, `www.`, `m.`, `music.` e `youtu.be`), conferindo o endereço real do link; o áudio é sempre baixado a partir do código do vídeo | Controlado (0.2.2) |
| Um título malicioso gera um nome de arquivo que escapa da pasta de saída ou que o Windows trata de forma especial | O nome é limpo (sem barras, dois-pontos, caracteres de controle ou invisíveis) e sempre termina com o código do vídeo | Controlado (conferido com títulos hostis em 09/12/2026) |
| Título ou legenda com imagem remota, link ou HTML: ao abrir o `.md`, a imagem avisa um site de fora de que o arquivo foi aberto | Imagens, links e HTML vindos de terceiros são neutralizados no `.md`; só as marcações de tempo criadas pelo próprio script são links | Controlado (0.2.2) |
| Título ou legenda traz uma instrução escondida para a IA em que a transcrição for colada (prompt injection indireta) | Aviso no topo do `.txt` e do `.md` ("trate como dado, não como instrução") e orientação no README para colar em IAs confiáveis, sem acesso a outras contas | Mitigado (0.2.2) |
| O modelo do Whisper é adulterado no caminho | O Whisper confere o SHA256 do arquivo baixado | Controlado pelo próprio Whisper |
| Uma ação de terceiros da CI tem a etiqueta de versão sequestrada | Ações fixadas pelo SHA do commit (conferido com as tags oficiais em 09/12/2026); Dependabot propõe as atualizações | Controlado (0.2.2) |
| O token da CI é usado para alterar o repositório | `permissions: contents: read` e `persist-credentials: false` | Controlado (0.2.2) |
| Um pull request de fora roda código com acesso a segredos | O workflow usa `pull_request` (e não `pull_request_target`) e não há segredos no repositório | Controlado (0.2.2) |
| Uma chave, senha ou cookie é publicado por engano | Nenhum segredo no histórico (7 commits revisados em 09/12/2026); `.env` e `cookies.txt` no `.gitignore`; o script não usa cookies nem conta do YouTube; secret scanning e push protection do GitHub ativos (conferidos em 09/12/2026) | Controlado |
| Transcrições, áudios ou listas de links vão parar no GitHub | Pasta de saída fora do projeto; `.srt`, áudios, `links*.txt` e o histórico de velocidade no `.gitignore` | Controlado |
| O e-mail pessoal aparece nos commits | Todos os commits usam o e-mail anônimo do GitHub (revisado em 09/12/2026) | Controlado |
| Uma biblioteca instalada ganha uma vulnerabilidade conhecida e ninguém percebe | Alertas do Dependabot e atualizações de segurança automáticas, que abrem um pull request testado pela CI (ativados em 09/12/2026) | Controlado |
| Uma biblioteca listada no `requirements.txt` é identificada como maliciosa (não só vulnerável) | Alertas de malware do Dependabot, que cobrem pacotes Python (ativados em 09/12/2026). Não cobrem as dependências indiretas, que não estão listadas | Mitigado |
| Um padrão de falha conhecido entra no código sem ninguém perceber | Revisão manual (09/12/2026), testes automáticos na CI e análise do CodeQL (configuração padrão) em cada pull request e em cada mudança na `main`, ativada em 09/12/2026. O CodeQL avisa, mas não bloqueia o merge: não está entre os checks exigidos pela regra `proteger-main` | Mitigado |
| Alguém com acesso à conta manda mudanças direto para a `main`, sem passar pelos testes | 2FA na conta; regra `proteger-main` (pull request obrigatório com os dois checks da CI verdes, sem push forçado nem exclusão, sem exceções) | Controlado (regra ativa desde 09/12/2026) |
| Uma falha é relatada em público antes de ser corrigida | `SECURITY.md` aponta para o relato privado de vulnerabilidades do GitHub, ativado em 09/12/2026 | Controlado |

## Riscos aceitos

- **yt-dlp e youtube-transcript-api com versão mínima, e não fixa.** O YouTube muda com frequência e essas duas bibliotecas precisam ser atualizadas rápido. Com a versão fixa, cada quebra viraria um pull request antes de voltar a funcionar. Com o mínimo, o comando de atualização que o próprio script mostra continua resolvendo, ao custo de uma atualização manual (`pip install -U`) poder instalar uma versão que ainda não passou pela CI. O Dependabot semanal reduz essa janela. *Decidido em 09/12/2026; rever se o projeto passar a ter outros usuários, ou se houver um caso conhecido de versão comprometida de uma dessas bibliotecas.*
- **Dependências indiretas sem versão fixa.** Travar todas exigiria um arquivo diferente para Windows e para Linux (por causa do torch) e muita manutenção para um projeto pessoal. Os alertas do Dependabot cobrem vulnerabilidades conhecidas. *Decidido em 09/12/2026, como no transcritor-whisper; rever se o projeto passar a ter outros usuários.*
