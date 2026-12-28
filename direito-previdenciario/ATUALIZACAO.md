# Rotina diária — O Puro Suco do Direito Previdenciário 🍋

Executada de segunda a sexta, 7h (Brasília). Objetivo: acrescentar as notícias novas mais relevantes em `data/items.json`, regenerar o site e enviar ao `main`.

## Passos
1. `git pull --ff-only` na raiz do repo.
2. Buscar notícias dos últimos 1–3 dias (WebSearch, com `allowed_domains` das fontes liberadas): legislação (DOU, Planalto, Câmara, Senado), jurisprudência (STF, STJ, TNU/CJF), INSS/gov.br, Agência Brasil, imprensa jurídica (Migalhas, Conjur, JOTA), IBDP.
3. Para cada candidata, validar com `python3 tools/fetch_meta.py URL`: título, data de publicação e `og:image`. Descartar páginas sem data ou fora do tema.
   - Usar a foto da própria matéria (`og:image`). Se for logotipo/imagem genérica, ou o site bloquear o robô, deixar `"image": ""` (o site usa o selo Tech Lemonade). Não burlar bloqueios.
4. Acrescentar em `data/items.json` (sem duplicar `url`):
   `id` = primeiros 10 caracteres de sha1(url), `url`, `title`, `summary`, `bullets` (2–4, só fatos presentes na fonte), `why` (por que importa), `category` (legislacao | jurisprudencia | inss | fiscal), `source`, `published` (AAAA-MM-DD), `collected` (hoje), `image`, `impact` (1–4).
5. `python3 build.py` — a principal mostra as 10 mais recentes; as demais vão para `arquivo/` organizadas por mês e data.
6. `git add -A && git commit -m "Edição AAAA-MM-DD" && git push origin main` (até 4 tentativas).

## Regras
- Só fatos verificáveis na fonte; nada inventado.
- Sem duplicar notícias; se não houver novidade relevante, não altere nada.
- Hosts fora da allowlist do ambiente não são acessíveis.
- O push não publica o site (`git.deploymentEnabled: false` no `vercel.json`; não remova). A publicação no Vercel é feita só quando o dono pedir; ao final, avise que a edição está pronta e ainda não publicada.
