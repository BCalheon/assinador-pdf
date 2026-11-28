# Assinador de PDF

App web instalável (PWA) para inserir uma assinatura escaneada (PDF, PNG ou JPG) em qualquer ponto de um PDF.
Tudo é processado no próprio aparelho; nenhum arquivo é enviado para servidor.

- `assinador.html`: código do app (fonte única).
- `build.py`: gera `docs/` (bibliotecas locais, ícones, manifesto e service worker para uso offline).
- `docs/`: versão publicada no GitHub Pages.

Para atualizar: edite `assinador.html`, rode `python build.py`, faça commit e push.
