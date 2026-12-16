# EduGest SaaS — Sistema Escolar Completo Multitenant (Normas MED Angola)

Sistema completo de Gestão Escolar (SaaS Multitenant) desenvolvido com **Django** (isolamento físico por Schema PostgreSQL via `django-tenants`), **Django REST Framework** e **Vue 3** (Composition API, Pinia, Vue Router) estilizado com **Tailwind CSS** e **Lucide Icons**.

---

## 🇦🇴 Adaptação Oficial ao Sistema de Ensino de Angola (MED)

O sistema foi rigorosamente ajustado às normas regulamentares do **Ministério da Educação de Angola (MED)**:

1. **Fórmulas Oficiais de Avaliação Trimestral:**
   $$MT = \frac{MAC + NPP + NPT}{3}$$
   - **MAC**: Média de Avaliação Contínua (mini-testes, tarefas, participação oral e trabalhos)
   - **NPP**: Nota da Prova do Professor
   - **NPT**: Nota da Prova Trimestral (ou Prova Geral)

2. **Escala de Classificação Qualitativa Oficial (0 a 20 Valores):**
   - **0.0 a 4.4 Valores:** *Mau*
   - **4.5 a 9.4 Valores:** *Medíocre* (Reprovado na disciplina / Deficiência)
   - **9.5 a 13.4 Valores:** *Suficiente* (Aprovado na disciplina)
   - **13.5 a 16.4 Valores:** *Bom*
   - **16.5 a 20.0 Valores:** *Muito Bom / Excelente*

3. **Critérios de Transição de Classe (Aproveitamento Global):**
   - **Aprovado / Transita de Classe:** Quando não possui mais de 2 deficiências e nenhuma em disciplinas-chave nucleares (Língua Portuguesa e Matemática).
   - **Admitido a Exame de Recurso:** Alunos com 1 ou 2 deficiências elegíveis a recurso.
   - **Não Aprovado / Retido:** 3 ou mais deficiências no final do ano letivo.

---

## ⚡ Novos Recursos Implementados

### 1. 📥 Importador em Lote de Alunos via Excel / CSV (`/alunos`)
- Suporte para upload de planilhas `.xlsx` e `.csv` (com detecção automática de delimitadores `,` ou `;`).
- Validação e cadastro instantâneo de centenas de alunos e atribuição automática às turmas.
- Botão para descarregar o **Modelo de Planilha Oficial (.CSV)** pronto a preencher.

### 2. 🛡️ Declaração de Matrícula com QR Code de Validação (`/declaracao`)
- Formatação protocolar canónica da República de Angola e Governo Provincial de Luanda.
- Geração de **QR Code criptográfico SVG** no documento impresso.
- Permite que bancos, embaixadas, postos de identificação (emissão de BI/Passaporte) e o SME verifiquem a autenticidade apontando a câmara do telemóvel.

### 3. 🌐 Portal Público de Verificação Digital (`/verificar/:code`)
- Rota pública e acessível sem login que valida se o documento impresso corresponde ao registo original no banco de dados da instituição, exibindo o selo verde de autenticidade.

---

## 🏛️ Estrutura do Projeto

```
eager-mendeleev/
├── backend/                  # API Django & Multitenancy
│   ├── config/               # Settings, routers e URLs públicas e por tenant
│   ├── apps/
│   │   ├── customers/        # Modelos Client (Tenant) e Domain (Public Schema)
│   │   ├── authentication/   # Modelo Custom User com RBAC (Admin, Professor, Aluno, Encarregado)
│   │   ├── academic/         # Anos Letivos, Cursos, Classes, Turmas, Disciplinas, Matrículas e OfficialDocument
│   │   ├── evaluations/      # Avaliações MED Angola (MAC, NPP, NPT), Pautas e Presenças
│   │   ├── finance/          # Categorias de Taxas, Faturas de Propina, Pagamentos e Recibos
│   │   └── communications/   # Comunicados Oficiais, Circulares e Ocorrências Disciplinares
│   └── requirements.txt
├── frontend/                 # Vue 3 SPA + Vite + Tailwind CSS
│   ├── src/
│   │   ├── api/              # Cliente Axios com injeção automática de header X-Tenant
│   │   ├── stores/           # Pinia Stores (auth.js, tenant.js)
│   │   ├── components/       # Layout (Sidebar, Header) e UI (StatCard, Modal, Badge)
│   │   └── views/            # Telas do SaaS, Direção, Professor, Finanças, Boletim e Declaração
│   └── package.json
└── README.md
```

---

## 🔑 Contas de Demonstração (Acesso com 1 Clique)

No cabeçalho do sistema e na tela de login, pode alternar instantaneamente entre os perfis:

| Perfil | Utilizador | Palavra-passe | Tenant / Schema |
| :--- | :--- | :--- | :--- |
| 🏫 **Diretor Escolar** | `diretor` | `123456` | `colegio_esperanca` |
| 👨‍🏫 **Professor** | `prof.silva` | `123456` | `colegio_esperanca` |
| 🎓 **Aluno / Encarregado** | `l.baptista` | `123456` | `colegio_esperanca` |
| 🌐 **SaaS Superadmin** | `admin` | `admin` | `public` |

---

## 💻 Endereços de Execução Local

- **Frontend (Vue 3 + Vite):** [http://localhost:5174/](http://localhost:5174/)
- **Backend API (Django):** [http://127.0.0.1:8002/](http://127.0.0.1:8002/)
- **Página de Verificação Pública de Exemplo:** [http://localhost:5174/verificar/MED-AO-2026-X8849](http://localhost:5174/verificar/MED-AO-2026-X8849)
- **Base de Dados PostgreSQL:** porta `5433` (DB: `escolar_db`, Utilizador: `escolar_user`)
