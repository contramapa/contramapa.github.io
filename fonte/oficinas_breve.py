#!/usr/bin/env python3
"""Oficinas "logo mais": imagens com o desfoque gravado no arquivo (pedido do Luiz, 2026-12-10). 🔒

Desfoque só em CSS não protege: a imagem nítida continua na rede. Por isso, enquanto uma oficina
não é liberada (fonte/embargo.py, OFICINAS_LIBERADAS), o site só publica:
  • img/oficinas/breve/<oficina>-NN.webp : versão reduzida a poucos pixels e desfocada, sem detalhe legível;
  • nada dos arquivos originais, nem títulos, legendas e resumos reais (ficam fora do repositório).

Os originais e os textos (oficinas_privado.py) ficam guardados fora do repositório publicado:
pasta do projeto site-oficinas-originais/ e a cópia local do Luiz (territoriar\\oficinas\\_web).

Uso:
  python3 fonte/oficinas_breve.py --gerar <origem>      gera img/oficinas/breve/ a partir dos originais
  python3 fonte/oficinas_breve.py --restaurar <origem> <oficina>   devolve os originais de uma oficina liberada
<origem> é a pasta que contém img/oficinas/<pasta>/ e oficinas_privado.py.
"""
import pathlib, shutil, sys, importlib.util

RAIZ = pathlib.Path(__file__).resolve().parent.parent
LARG = 360  # largura das versões desfocadas


def _privado(origem):
    spec = importlib.util.spec_from_file_location('oficinas_privado', origem / 'oficinas_privado.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def borrar(src, dst):
    from PIL import Image, ImageFilter
    im = Image.open(src).convert('RGB')
    h = round(im.height * LARG / im.width)
    # reduz a 16 px de largura: nenhum texto, rótulo ou traço do mapa sobrevive; só as manchas de cor
    im = im.resize((16, max(1, round(16 * im.height / im.width))), Image.BOX).filter(ImageFilter.GaussianBlur(1.2))
    im = im.resize((LARG, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14))
    im.save(dst, 'WEBP', quality=48, method=6)


def gerar(origem):
    priv = _privado(origem)
    out = RAIZ / 'img' / 'oficinas' / 'breve'
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for oid, (pasta, itens) in priv.OF_GAL.items():
        for i, (f, *_r) in enumerate(itens, 1):
            borrar(origem / 'img' / 'oficinas' / pasta / f'{f}-p.webp', out / f'{oid}-{i:02d}.webp')
            n += 1
    print(f'🔒 {n} imagens desfocadas em img/oficinas/breve/')


def restaurar(origem, oid):
    priv = _privado(origem)
    pasta, _ = priv.OF_GAL[oid]
    shutil.copytree(origem / 'img' / 'oficinas' / pasta, RAIZ / 'img' / 'oficinas' / pasta, dirs_exist_ok=True)
    print(f'✅ originais de {oid} devolvidos em img/oficinas/{pasta}/. Copie também OF_GAL["{oid}"] e o resumo '
          f'de oficinas_privado.py para fonte/build.py, troque o flag em fonte/embargo.py e rode build.py.')


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == '--gerar':
        gerar(pathlib.Path(sys.argv[2]))
    elif len(sys.argv) >= 4 and sys.argv[1] == '--restaurar':
        restaurar(pathlib.Path(sys.argv[2]), sys.argv[3])
    else:
        print(__doc__)
