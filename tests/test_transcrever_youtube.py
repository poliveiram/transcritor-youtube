"""
Testes automáticos do transcritor-youtube.

Eles conferem as partes mais frágeis do script sem acessar o YouTube nem rodar o Whisper:
nomes de arquivo, parágrafos, marcação de tempo, formatos de saída, escolha da legenda,
pausa entre vídeos, reação a bloqueio e estimativa de tempo.

Como rodar (com o .venv ligado, na pasta do projeto):
    pytest
"""

import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

import transcrever_youtube as t


# ---------------------------------------------------------------------------
# Ajudantes
# ---------------------------------------------------------------------------

VIDEO = t.Video(
    id="baGucQL3VAE",
    titulo='Pão de alho: "amador" vs profissional #shorts #chef',
    duracao=137,
    canal="Canal do Chef",
    publicado_em="20251103",
)
FONTE = t.Fonte(descricao="legenda automática do YouTube", idioma="pt")


def legenda_falsa(codigo: str, automatica: bool):
    """Imita uma legenda da biblioteca youtube-transcript-api, só com o que o script usa."""
    return SimpleNamespace(language_code=codigo, language=codigo, is_generated=automatica)


# ---------------------------------------------------------------------------
# Pergunta de formato
# ---------------------------------------------------------------------------

def test_enter_sem_digitar_escolhe_md():
    assert t.OPCOES[""] == ["md"]


def test_opcao_4_gera_os_tres_formatos():
    assert sorted(t.OPCOES["4"]) == ["md", "srt", "txt"]


def test_resposta_invalida_pergunta_de_novo():
    respostas = iter(["7", "abc", "1"])
    assert t.perguntar_formato(entrada=lambda _: next(respostas)) == ["txt"]


# ---------------------------------------------------------------------------
# Nome do arquivo
# ---------------------------------------------------------------------------

def test_nome_sem_hashtags_nem_aspas():
    assert t.nome_de_arquivo(VIDEO) == "Pão de alho amador vs profissional [baGucQL3VAE]"


def test_nome_sem_emojis_e_sem_caracteres_proibidos_no_windows():
    video = t.Video("XXXXXXXXXXX", '🔥 Discovery 🚀 | Aula 3: "entrevistas" / parte 1?')
    assert t.nome_de_arquivo(video) == "Discovery Aula 3 entrevistas parte 1 [XXXXXXXXXXX]"


def test_nome_longo_e_cortado_sem_partir_palavra():
    video = t.Video("XXXXXXXXXXX", "palavra " * 30)
    nome = t.nome_de_arquivo(video)
    titulo = nome.removesuffix(" [XXXXXXXXXXX]")
    assert len(titulo) <= t.TAMANHO_MAXIMO_NOME
    assert titulo.endswith("palavra")


def test_titulo_so_com_hashtags_vira_so_o_id():
    assert t.nome_de_arquivo(t.Video("XXXXXXXXXXX", "#shorts #chef")) == "[XXXXXXXXXXX]"


# ---------------------------------------------------------------------------
# Tempo e datas
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "segundos, esperado",
    [(0, "00:00"), (65, "01:05"), (3599, "59:59"), (3725, "1:02:05")],
)
def test_marcacao_de_tempo(segundos, esperado):
    assert t.tempo_curto(segundos) == esperado


def test_marcacao_de_tempo_do_srt():
    assert t.tempo_srt(3725.5) == "01:02:05,500"


def test_data_de_publicacao():
    assert t.data_legivel("20251103") == "2025-11-03"
    assert t.data_legivel(None) is None
    assert t.data_legivel("ontem") is None


# ---------------------------------------------------------------------------
# Parágrafos
# ---------------------------------------------------------------------------

def test_pausa_longa_abre_paragrafo_novo():
    trechos = [
        t.Trecho(0, 2, "olá pessoal"),
        t.Trecho(2, 4, "tudo bem"),
        t.Trecho(10, 12, "depois da pausa"),  # 6 s de silêncio
    ]
    assert t.montar_paragrafos(trechos) == [(0, "olá pessoal tudo bem"), (10, "depois da pausa")]


def test_legenda_sem_pontuacao_nao_vira_um_paragrafo_gigante():
    trechos = [t.Trecho(i * 3, i * 3 + 3, "palavras sem nenhuma pontuação aqui") for i in range(200)]
    paragrafos = t.montar_paragrafos(trechos)
    assert len(paragrafos) > 1
    limite = t.TAMANHO_MAXIMO_PARAGRAFO + len("palavras sem nenhuma pontuação aqui") + 1
    assert all(len(texto) <= limite for _, texto in paragrafos)


def test_paragrafo_grande_fecha_no_fim_da_frase():
    frase = "Esta é uma frase completa com bastante texto para encher o parágrafo."
    trechos = [t.Trecho(i * 4, i * 4 + 4, frase) for i in range(30)]
    for _, texto in t.montar_paragrafos(trechos):
        assert texto.endswith(".")


# ---------------------------------------------------------------------------
# Formatos de saída
# ---------------------------------------------------------------------------

TRECHOS = [
    t.Trecho(0, 2, "olá pessoal"),
    t.Trecho(2, 4, "hoje é pão de alho"),
    t.Trecho(7, 9, "primeiro o amador"),
]


def test_txt_tem_cabecalho_e_paragrafos_com_tempo():
    txt = t.texto_txt(TRECHOS, VIDEO, FONTE)
    assert 'Título: Pão de alho: "amador" vs profissional #shorts #chef\n' in txt
    assert "Link: https://www.youtube.com/watch?v=baGucQL3VAE" in txt
    assert "Publicado em: 2025-11-03" in txt
    assert "Fonte: legenda automática do YouTube" in txt
    assert "[00:00] olá pessoal hoje é pão de alho" in txt
    assert "[00:07] primeiro o amador" in txt


def test_md_tem_propriedades_e_tempo_clicavel():
    md = t.texto_md(TRECHOS, VIDEO, FONTE)
    propriedades, corpo = md.split("---\n")[1], md.split("---\n")[2]
    assert 'canal: "Canal do Chef"' in propriedades
    assert "publicado_em: 2025-11-03" in propriedades
    assert 'idioma: "pt"' in propriedades
    assert "[00:07](https://youtu.be/baGucQL3VAE?t=7) primeiro o amador" in corpo


def test_md_titulo_com_aspas_continua_valido():
    md = t.texto_md(TRECHOS, VIDEO, FONTE)
    linha = next(linha for linha in md.splitlines() if linha.startswith("titulo: "))
    # O valor entre aspas é lido de volta exatamente como o título original.
    assert json.loads(linha.removeprefix("titulo: ")) == VIDEO.titulo


def test_md_titulo_do_corpo_sem_hashtags():
    md = t.texto_md(TRECHOS, VIDEO, FONTE)
    assert '\n# Pão de alho: "amador" vs profissional\n' in md


def test_md_deixa_de_fora_o_que_o_youtube_nao_informou():
    video = t.Video("XXXXXXXXXXX", "Sem metadados")
    md = t.texto_md(TRECHOS, video, FONTE)
    assert "canal:" not in md
    assert "publicado_em:" not in md
    assert "duracao:" not in md


def test_srt_numera_os_trechos_com_tempo():
    srt = t.texto_srt(TRECHOS[:1])
    assert srt == "1\n00:00:00,000 --> 00:00:02,000\nolá pessoal\n"


def test_salvar_cria_um_arquivo_por_formato(tmp_path):
    salvos = t.salvar(TRECHOS, VIDEO, FONTE, ["txt", "srt", "md"], tmp_path)
    assert sorted(Path(nome).suffix for nome in salvos) == [".md", ".srt", ".txt"]
    assert all((tmp_path / nome).exists() for nome in salvos)


# ---------------------------------------------------------------------------
# Segurança: conteúdo escrito por terceiros e links aceitos
# ---------------------------------------------------------------------------

def test_txt_e_md_comecam_com_o_aviso_de_conteudo_de_terceiros():
    assert t.texto_txt(TRECHOS, VIDEO, FONTE).startswith(f"Aviso: {t.AVISO_TERCEIROS}\n")
    md = t.texto_md(TRECHOS, VIDEO, FONTE)
    assert md.split("---\n")[2].lstrip().startswith(f"> **Aviso:** {t.AVISO_TERCEIROS}")


def test_srt_nao_tem_aviso():
    assert "Aviso" not in t.texto_srt(TRECHOS)


def test_md_neutraliza_imagem_link_e_html_vindos_de_terceiros():
    video = t.Video("XXXXXXXXXXX", "Aula ![x](https://rastreador.exemplo/a.png)")
    trechos = [t.Trecho(0, 2, "veja [aqui](https://site.exemplo) <img src=https://rastreador.exemplo/b.png>")]
    md = t.texto_md(trechos, video, FONTE)
    corpo = md.split("---\n")[2]
    assert "![x](" not in corpo
    assert "[aqui](" not in corpo
    assert re.search(r"(?<!\\)<img", corpo) is None  # todo "<" vindo de terceiros fica com "\\" na frente
    assert "\\<img" in corpo
    # A marcação de tempo, criada pelo próprio script, continua sendo um link.
    assert "[00:00](https://youtu.be/XXXXXXXXXXX?t=0)" in corpo


def test_md_mantem_o_titulo_original_nas_propriedades():
    video = t.Video("XXXXXXXXXXX", "Aula ![x](https://rastreador.exemplo/a.png)")
    md = t.texto_md(TRECHOS, video, FONTE)
    linha = next(linha for linha in md.splitlines() if linha.startswith("titulo: "))
    assert json.loads(linha.removeprefix("titulo: ")) == video.titulo


@pytest.mark.parametrize(
    "link",
    [
        "https://www.youtube.com/watch?v=XXXXXXXXXXX",
        "https://youtu.be/XXXXXXXXXXX",
        "youtube.com/shorts/XXXXXXXXXXX",
        "https://m.youtube.com/watch?v=XXXXXXXXXXX",
        "https://music.youtube.com/watch?v=XXXXXXXXXXX",
        "https://www.youtube.com/playlist?list=PL123",
    ],
)
def test_aceita_links_do_youtube(link):
    assert t.link_do_youtube(link) is not None


@pytest.mark.parametrize(
    "link",
    [
        "https://outro-site.exemplo/video.mp4",
        "https://youtube.com@outro-site.exemplo/x",  # o endereço de verdade é outro-site.exemplo
        "https://outro-site.exemplo/?youtube.com",
        "https://naoeyoutube.com/watch?v=XXXXXXXXXXX",
        "file:///C:/Users/arquivo.mp4",
        "javascript:alert(1)",
        "ftp://youtube.com/x",
    ],
)
def test_recusa_links_de_fora_do_youtube(link):
    assert t.link_do_youtube(link) is None


def test_link_de_fora_do_youtube_vira_falha_sem_ser_aberto(monkeypatch):
    abertos = []
    monkeypatch.setattr(t, "expandir_link", lambda link: abertos.append(link) or [])
    resultado = t.Resultado()
    t.coletar_videos(["https://outro-site.exemplo/video.mp4"], resultado)
    assert abertos == []
    assert resultado.falhas == [("https://outro-site.exemplo/video.mp4", "não é um link do YouTube")]
    assert resultado.sugerir_atualizacao is False


# ---------------------------------------------------------------------------
# Legendas
# ---------------------------------------------------------------------------

def test_prefere_legenda_feita_pelo_canal_no_idioma_pedido():
    legendas = [legenda_falsa("pt", True), legenda_falsa("en", False), legenda_falsa("pt-BR", False)]
    escolhida = t.escolher_legenda(legendas, "pt")
    assert (escolhida.language_code, escolhida.is_generated) == ("pt-BR", False)


def test_sem_o_idioma_pedido_usa_a_legenda_original():
    legendas = [legenda_falsa("de", False), legenda_falsa("en", True)]
    assert t.escolher_legenda(legendas, "pt").language_code == "en"


def test_sem_legenda_nenhuma():
    assert t.escolher_legenda([], "pt") is None


def test_trechos_da_legenda_sem_sobreposicao_de_tempo():
    itens = [SimpleNamespace(text="oi\nmundo", start=0.0, duration=5.0), SimpleNamespace(text="tchau", start=3.0, duration=2.0)]
    trechos = t.trechos_da_legenda(itens)
    assert trechos[0] == t.Trecho(0.0, 3.0, "oi mundo")  # termina quando o próximo começa


# ---------------------------------------------------------------------------
# Arquivos e links
# ---------------------------------------------------------------------------

def test_reconhece_videos_ja_transcritos(tmp_path):
    for nome in ["A [AAAAAAAAAAA].txt", "B [BBBBBBBBBBB].md", "C [CCCCCCCCCCC].srt", "outro.txt", "D [DDDDDDDDDDD].mp3"]:
        (tmp_path / nome).write_text("x")
    assert t.ids_ja_transcritos(tmp_path) == {"AAAAAAAAAAA", "BBBBBBBBBBB", "CCCCCCCCCCC"}


def test_arquivo_de_links_ignora_linhas_vazias_e_comentarios(tmp_path):
    arquivo = tmp_path / "links.txt"
    arquivo.write_text("﻿# meus vídeos\n\nhttps://a\n   https://b   \n", encoding="utf-8")
    assert t.ler_arquivo_de_links(arquivo) == ["https://a", "https://b"]


# ---------------------------------------------------------------------------
# Pausa e reação a bloqueio (sem esperar de verdade)
# ---------------------------------------------------------------------------

@pytest.fixture
def esperas(monkeypatch):
    """Troca o 'esperar' do script por uma lista que só anota quanto tempo ele esperaria."""
    anotadas = []
    monkeypatch.setattr(t.time, "sleep", anotadas.append)
    return anotadas


def test_ate_5_videos_nao_ha_pausa(esperas):
    for posicao in range(1, 6):
        t.pausar_entre_videos(posicao, 5)
    assert esperas == []


def test_mais_de_5_videos_pausa_entre_eles_mas_nao_depois_do_ultimo(esperas):
    for posicao in range(1, 9):
        t.pausar_entre_videos(posicao, 8)
    assert len(esperas) == 7
    assert all(t.PAUSA_ENTRE_VIDEOS[0] <= espera <= t.PAUSA_ENTRE_VIDEOS[1] for espera in esperas)


def test_bloqueio_passageiro_espera_e_tenta_de_novo(esperas):
    api = pytest.importorskip("youtube_transcript_api")
    tentativas = []

    def pedido():
        tentativas.append(1)
        if len(tentativas) <= 2:
            raise api.RequestBlocked("XXXXXXXXXXX")
        return "legenda"

    assert t.com_novas_tentativas(pedido) == "legenda"
    assert esperas == [30, 60]


def test_bloqueio_que_continua_para_o_lote(esperas):
    api = pytest.importorskip("youtube_transcript_api")

    def pedido():
        raise api.RequestBlocked("XXXXXXXXXXX")

    with pytest.raises(t.LoteInterrompido):
        t.com_novas_tentativas(pedido)
    assert esperas == list(t.ESPERAS_BLOQUEIO)


# ---------------------------------------------------------------------------
# Estimativa de tempo do Whisper
# ---------------------------------------------------------------------------

@pytest.fixture
def historicos(monkeypatch, tmp_path):
    """Aponta os dois arquivos de histórico para uma pasta temporária (nada no seu computador é tocado)."""
    proprio = tmp_path / "historico_velocidade.json"
    whisper = tmp_path / "transcritor-whisper.json"
    monkeypatch.setattr(t, "ARQUIVO_HISTORICO", proprio)
    monkeypatch.setattr(t, "HISTORICO_TRANSCRITOR_WHISPER", whisper)
    return proprio, whisper


def test_estimativa_generica_sem_nenhuma_medicao(historicos):
    assert t.fator_velocidade("small") == (t.VELOCIDADE_INICIAL["small"], "generico")


def test_estimativa_usa_o_transcritor_whisper_na_primeira_vez(historicos):
    _, whisper = historicos
    whisper.write_text(json.dumps({"small": {"segundos_audio": 100, "segundos_processamento": 20}}))
    assert t.fator_velocidade("small") == (0.2, "transcritor-whisper")


def test_estimativa_aprende_com_as_proprias_rodadas(historicos):
    _, whisper = historicos
    whisper.write_text(json.dumps({"small": {"segundos_audio": 100, "segundos_processamento": 20}}))
    t.registrar_velocidade("small", 100, 30)
    assert t.fator_velocidade("small") == (0.3, "medido")
