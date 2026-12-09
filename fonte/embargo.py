"""Embargo das séries ainda não publicadas nas redes (pedido do Luiz, 2026-12-09). ⏳

Enquanto a data não chega, mapas, gráficos e textos da série aparecem desfocados no site,
com o selo "em breve". O site.js tira o desfoque sozinho no horário, sem novo deploy.
Para liberar antes, troque a data por None e rode fonte/build.py (e fonte/og.py para a prévia).

Atenção: o desfoque é só visual (CSS). Os arquivos de imagem continuam abertos pela URL direta.
"""
import datetime as _dt

EMBARGO = {
    # página da série: (data e hora de liberação com fuso, texto do selo)
    'serie-limpeza-urbana.html': ('2026-12-15T19:20:00-03:00', 'Em breve · 15/12 às 19h20'),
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
