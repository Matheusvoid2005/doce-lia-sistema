<!-- Ajuda: Claude -->
# regras_ci.md · Como a equipe trabalha no doce-lia-sistema

> Para **todos da equipe** e para **assistentes de IA** (Claude, Copilot, ChatGPT etc.).
> As regras de código (views em classe, choices, toast, máscaras, Design System, testes) estão no **`CLAUDE.md`**: leia primeiro.
> Este arquivo cuida do **fluxo de trabalho em equipe**: branch, Pull Request, CI e deploy.
> Dono do repositório: o professor (`peri03bt`). Os alunos são colaboradores. Todos trabalham no **mesmo projeto**, como uma equipe de verdade.

---

## 1. O caminho de toda mudança

```
issue/tarefa → branch sua → commits → Pull Request → CI verde → revisão → merge na main → deploy na Azure
```

| Peça | Onde | Quando roda | O que faz |
|---|---|---|---|
| **CI** | `.github/workflows/ci.yml` | em todo Pull Request para a `main` | instala o `requirements.txt`, roda `check`, `makemigrations --check`, `collectstatic` e os testes |
| **CD** | workflow da Azure (`main_doce-lia-*.yml`, criado pelo Centro de Implantação) | a cada merge na `main` | publica o site na Azure (quando a hospedagem estiver ligada) |

---

## 2. Regras de ouro

1. **Ninguém faz push direto na `main`.** A `main` é protegida: só entra por Pull Request.
2. **Uma branch por tarefa**, criada a partir da `main` atualizada. Nome: `seunome/o-que-faz`, curto, sem acento, com hífen (ex.: `raul/ajusta-rodape`, `luan/teste-taxa-zona`).
3. **Só faça o merge com o CI ✓ verde e 1 aprovação** de outra pessoa da equipe ou do professor.
4. **Segredo nunca no código, nos commits nem no PR.** Isso vale para `DJANGO_SECRET_KEY`, senhas, `DJANGO_DB_PASSWORD` e tokens. Use o `.env` (que nunca vai pro git) e, na Azure, as Variáveis de ambiente.
5. **Nunca suba** `.env`, `db.sqlite3`, `media/`, `.venv/` nem `staticfiles/`.
6. **Não mexa no `ci.yml` nem no workflow da Azure** para "passar à força": nada de remover passo, comentar teste ou usar `continue-on-error`. Mudou o CI? Só com o professor.
7. **Só dados fictícios** em teste, exemplo e banco de desenvolvimento.
8. **Primeira linha** de todo arquivo que você (ou a IA) criar ou alterar: `# Ajuda: <quem ajudou>` (em HTML: `{# Ajuda: ... #}`; em Markdown: `<!-- Ajuda: ... -->`).

---

## 3. Passo a passo de cada tarefa

1. **Atualize a main:** GitHub Desktop → `main` → **Fetch origin** → **Pull origin**.
2. **Crie a branch:** *Current branch* → **New branch** → `seunome/o-que-faz` (base: `main`).
3. **Faça a mudança mínima** que resolve a tarefa, seguindo o `CLAUDE.md`.
4. **Teste no seu PC, nesta ordem**, e só siga se tudo passar:
   ```bash
   python manage.py check
   python manage.py makemigrations --check --dry-run
   python manage.py test
   python manage.py runserver   # abra as páginas que você mexeu
   ```
5. **Commit:** mensagem no imperativo, até 50 caracteres (`feat: adiciona rodapé com horário`, `fix: corrige taxa da zona 3`).
6. **Publish branch** e **Create Pull Request**, preenchendo:
   - **Título:** igual ao commit.
   - **Descrição:** o que mudou, por que mudou e como testar (quais páginas abrir).
   - **Checklist:**
     - [ ] testes passando no PC
     - [ ] sem segredo no código
     - [ ] migração criada (se mudou model)
     - [ ] doc atualizada (se mudou regra ou rota)
7. **Espere o CI** dentro do PR, de 1 a 3 minutos. Bolinha amarela quer dizer rodando; ✓ verde, ok; ✗ vermelho, erro. Se der ✗, clique em **Details**, leia o passo vermelho, corrija **na mesma branch**, faça commit e push, e o CI roda de novo.
8. **Peça revisão** a um colega: *Reviewers* no PR. Quem revisa lê o código, testa e aprova (**Approve**) ou pede mudança.
9. **Merge:** com o CI verde e a aprovação, use **Squash and merge** e depois **Delete branch**.
10. **Volte para a main** no GitHub Desktop e faça **Fetch/Pull** antes da próxima tarefa.

---

## 4. Trabalho em equipe sem conflito

- **Combine quem mexe em quê** antes de começar: uma tarefa por pessoa, de preferência em arquivos diferentes.
- **Branch curta:** abra o PR no mesmo dia. Quanto mais a branch fica parada, mais conflito aparece.
- **Conflito no PR?** Na sua branch: **Fetch origin** e depois *Branch → Update from main*. Resolva no VS Code (fique com as duas partes certas), rode os testes, faça commit e push.
- **Não aprove o próprio PR**, nem PR que você não testou.
- **Revisão é sobre o código, não sobre a pessoa:** sugira com exemplo ("e se usar `reverse('cardapio')` aqui?").

---

## 5. Variáveis de ambiente deste projeto (nomes exatos)

No PC elas ficam no `.env` (copie o `.env.example`). Na Azure, ficam nas Variáveis de ambiente do App Service. **A IA nunca deve pedir nem sugerir os valores secretos.**

| Variável | No PC | Na Azure |
|---|---|---|
| `DJANGO_SECRET_KEY` | gerada por você | gerada só para produção |
| `DJANGO_DEBUG` | `True` | `False` |
| `DJANGO_HTTPS` | `False` | `True` |
| `DJANGO_DB_HOST` | vazio (usa SQLite) | `<servidor>.postgres.database.azure.com` |
| `DJANGO_DB_NAME` / `DJANGO_DB_USER` / `DJANGO_DB_PASSWORD` | vazio | os do banco da Azure |
| `DJANGO_DB_SSLMODE` | `prefer` | `require` |
| `DJANGO_MEDIA_ROOT` | vazio | `/home/media` |
| `WEBSITE_HOSTNAME` | não existe | criada sozinha pela Azure (não cadastre) |

Detalhes: `docs/deploy-e-ambientes.md`.

---

## 6. Quando o CI fica vermelho

| Passo que falhou | Causa provável | O que fazer |
|---|---|---|
| Instalar as dependências | pacote faltando ou versão errada | ajuste o `requirements.txt` com versão fixa (`==`) |
| `check` | erro no `settings.py`, URL ou model | leia a mensagem e corrija o arquivo indicado |
| `makemigrations --check` | mudou model e esqueceu a migração | `python manage.py makemigrations`, commit na branch |
| `collectstatic` | arquivo de CSS/JS citado e inexistente | corrija o caminho ou o arquivo |
| testes | uma regra quebrou | rode `python manage.py test` no PC, ache o teste e corrija o código (não apague o teste) |
| botão de merge bloqueado | CI vermelho ou falta aprovação | é de propósito: resolva antes |
| push recusado na `main` | proteção funcionando | crie uma branch e abra um PR |

---

## 7. O que a IA NÃO deve fazer neste repositório

- Fazer commit, push ou merge sem o pedido explícito de quem está trabalhando.
- Escrever ou repetir senhas, a `SECRET_KEY` ou valores do `.env`.
- Desligar a proteção da `main`, o CI, testes ou o HTTPS.
- Mexer em arquivos fora do que a tarefa pede.
- Mencionar a IA em mensagens de commit ou de PR (regra do `CLAUDE.md`).
