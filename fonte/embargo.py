"""Embargo das séries ainda não publicadas nas redes (pedido do Luiz, 2026-12-09). ⏳

Enquanto a data não chega, mapas, gráficos e textos da série aparecem desfocados no site,
com o selo "logo mais". O site.js tira o desfoque sozinho no horário, sem novo deploy.
Para liberar antes, troque a data por None e rode fonte/build.py (e fonte/og.py para a prévia).

Atenção: o desfoque é só visual (CSS). Os arquivos de imagem continuam abertos pela URL direta.
"""
import datetime as _dt

EMBARGO = {
    # página da série: (data e hora de liberação com fuso, texto do selo)
    'serie-limpeza-urbana.html': ('2026-12-15T19:20:00-03:00', 'Logo mais · 15/12 às 19h20'),
}

# imagens de cada série embargada (para a prévia de compartilhamento em fonte/og.py)
IMAGENS = {
    'serie-limpeza-urbana.html': ['varricao-zl2', 'varricao-zo', 'lu-frequencia', 'lu-raca', 'lu-empregos'],
}


def ativo(pagina, agora=None):
    """Devolve (data, selo) se a página ainda está embargada, senão None."""
    e = EMBARGO.get(pagina)
    if not e or not e[0]:
        return None
    agora = agora or _dt.datetime.now(_dt.timezone.utc)
    return e if agora < _dt.datetime.fromisoformat(e[0]) else None


# ───────── Oficinas logo mais, sem data (pedido do Luiz, 2026-12-10) 🔒 ─────────
# Todas as oficinas viram posts futuros. Até lá ficam "Logo mais" no site, com a estrutura de pé
# (código, período, instituição, título e estante), mas sem o conteúdo: resumo e fichas viram texto
# provisório e as imagens são versões com o desfoque GRAVADO no arquivo (img/oficinas/breve/).
# Os originais NÃO estão no repositório publicado (guardados fora dele; ver fonte/oficinas_breve.py).
#
# Para liberar uma oficina quando a data sair:
#   1. troque False por True aqui;
#   2. devolva as imagens originais para img/oficinas/<pasta>/  (python3 fonte/oficinas_breve.py --restaurar <origem>);
#   3. rode python3 fonte/build.py.
OFICINAS_LIBERADAS = {
    'arqc1820262': False,  # Chegança e Assembleia de Conceitos Vivos (UFBA, 2026.2)
    'arqc1820261': False,  # Vida Urbana, Transporte e Mobilidade, Bonocô (UFBA, 2026.1)
    'opgm20233': False,    # Planejamento e Governança Metropolitana, Maceió (UFABC, 2023.3)
    'opu20232': False,     # Planejamento Urbano, Taboão da Serra (UFABC, 2023.2)
    'opapir20231': False,  # Áreas Periurbanas, Interioranas e Rurais, Maricá (UFABC, 2023.1)
    'opmmr20223': False,   # Macro e Mesorregional, Tocantins (UFABC, 2022.3)
}
SELO_OFICINA = ('', 'Logo mais')  # sem data: o selo não traz dia nem hora


def oficina(oid):
    """Devolve ('', 'Logo mais') se a oficina ainda não foi liberada, senão None."""
    return None if OFICINAS_LIBERADAS.get(oid, True) else SELO_OFICINA
