# Feature Specification: Idea Bank (Banco de Ideias)

**Feature Branch**: `002-idea-bank`
**Created**: 2026-05-22
**Status**: Draft
**Input**: User description: "quero que você implemente o banco de ideias que esta na @internal-docs/documents/auropost-requisites.md, com um adendo que ele deve ser para o nosso user usar de template para a IA dele na hora de gerar os posts. Então na hora de gerar uma imagem para agendar, deve ter um btn para buscar a ideia do idea bank que o user vai querer usar para alimentar a IA dele"

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Criar ideia manualmente no Banco de Ideias (Priority: P1)

O usuário acessa o Banco de Ideias e registra uma ideia de conteúdo com título, descrição, canais sugeridos, prioridade e arquivos de referência. Essa ideia ficará disponível como template para alimentar a IA na hora de gerar posts.

**Why this priority**: É a funcionalidade core do Idea Bank. Sem ela não há ideias para usar como template. Toda a integração com o gerador de posts depende de ideias previamente cadastradas.

**Independent Test**: Pode ser testado integralmente acessando a tela do Idea Bank, criando uma ideia e verificando que ela aparece listada com status "Suggested".

**Acceptance Scenarios**:

1. **Given** o usuário está autenticado e acessa o Banco de Ideias, **When** preenche o formulário com título, descrição, prioridade e clica em "Salvar", **Then** a ideia é criada com status "Suggested" e aparece na listagem.
2. **Given** o usuário está criando uma ideia, **When** tenta salvar sem preencher o título, **Then** o sistema exibe validação e bloqueia o envio.
3. **Given** o usuário está criando uma ideia, **When** anexa até 5 arquivos (PNG, JPEG, PDF) e salva, **Then** os arquivos são associados à ideia e ficam acessíveis.
4. **Given** o usuário está criando uma ideia, **When** tenta anexar mais de 5 arquivos, **Then** o sistema bloqueia e informa o limite.

---

### User Story 2 - Gerenciar status das ideias (Priority: P2)

O usuário pode aprovar, rejeitar, arquivar ou restaurar ideias. Ideias aprovadas ficam disponíveis para uso como template ao gerar posts.

**Why this priority**: O fluxo de aprovação é o que qualifica uma ideia para uso como template. Sem ele, não há como distinguir ideias prontas para uso de rascunhos ou ideias descartadas.

**Independent Test**: Pode ser testado criando uma ideia e alterando seu status entre Suggested → Approved → Rejected → (Restore) → Suggested.

**Acceptance Scenarios**:

1. **Given** uma ideia com status "Suggested", **When** o usuário clica em "Aprovar", **Then** o status muda para "Approved" e a ação "Incluir no Calendário" fica disponível.
2. **Given** uma ideia com status "Suggested", **When** o usuário clica em "Rejeitar", **Then** o status muda para "Rejected" e a ação "Restaurar" fica disponível.
3. **Given** uma ideia com status "Rejected", **When** o usuário clica em "Restaurar", **Then** o status volta para "Suggested".
4. **Given** uma ideia com status "Approved", **When** o usuário clica em "Arquivar", **Then** o status muda para "Archived".
5. **Given** uma ideia está "In Calendar", **When** o usuário visualiza o Idea Bank, **Then** a ideia aparece com indicação visual de que já foi incorporada ao calendário.

---

### User Story 3 - Usar ideia do Idea Bank ao gerar post/imagem (Priority: P1)

Na tela de geração de post/imagem para agendamento, o usuário encontra um botão "Buscar do Idea Bank" que abre um seletor. O usuário escolhe uma ideia aprovada, e o conteúdo dela (título, descrição, canais sugeridos, arquivos de referência) é carregado automaticamente como template/contexto para a IA gerar o conteúdo.

**Why this priority**: É o principal diferencial desta feature conforme solicitado — a ponte entre o Idea Bank e o pipeline de geração. Sem isso, o Idea Bank seria apenas um repositório passivo.

**Independent Test**: Pode ser testado na tela de criação de conteúdo, clicando no botão, selecionando uma ideia aprovada, e verificando que os campos da geração de IA são preenchidos com os dados da ideia.

**Acceptance Scenarios**:

1. **Given** o usuário está na tela de geração de post/imagem, **When** clica no botão "Buscar do Idea Bank", **Then** um modal/drawer se abre listando ideias com status "Approved".
2. **Given** o modal do Idea Bank está aberto, **When** o usuário seleciona uma ideia, **Then** os dados da ideia (título, descrição, canais sugeridos) são carregados como contexto/template para a IA.
3. **Given** uma ideia com arquivos de referência foi selecionada, **When** o contexto é carregado, **Then** os arquivos ficam disponíveis como referência visual para a geração.
4. **Given** o modal está aberto, **When** não há ideias com status "Approved", **Then** o sistema exibe mensagem orientando o usuário a aprovar ideias no Idea Bank.
5. **Given** o usuário selecionou uma ideia como template, **When** solicita a geração à IA, **Then** a IA usa o conteúdo da ideia como contexto principal, podendo ser editado antes de confirmar.
6. **Given** o usuário carregou uma ideia como template, **When** decide não usá-la, **Then** pode limpar a seleção e usar o formulário padrão.

---

### User Story 4 - Filtrar e buscar ideias no Idea Bank (Priority: P3)

O usuário pode filtrar ideias por status, prioridade e canal para encontrar rapidamente a ideia desejada ao selecionar um template para a IA.

**Why this priority**: Melhora a usabilidade especialmente quando o Idea Bank cresce. Não bloqueia o funcionamento core, mas é essencial para a experiência de longo prazo.

**Independent Test**: Pode ser testado criando múltiplas ideias com diferentes status e prioridades, e aplicando filtros para verificar que apenas as ideias corretas aparecem.

**Acceptance Scenarios**:

1. **Given** o Idea Bank tem ideias com diferentes status, **When** o usuário aplica o filtro "Approved", **Then** apenas ideias aprovadas são exibidas.
2. **Given** o usuário digita um texto na busca, **When** confirma, **Then** apenas ideias cujo título ou descrição contém o texto são exibidas.
3. **Given** o modal de seleção de template está aberto, **When** o usuário filtra por canal (ex.: Instagram), **Then** apenas ideias com aquele canal sugerido aparecem.

---

### Edge Cases

- O que acontece quando o usuário tenta salvar uma ideia com título duplicado?
- Como o sistema se comporta quando a ideia selecionada como template tem arquivos de referência muito grandes?
- O que acontece se o usuário mudar o status de uma ideia que já está sendo usada como template em uma geração em andamento?
- Como o sistema lida com ideias no status "In Calendar" — elas devem aparecer no seletor de template?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O sistema DEVE permitir que o usuário crie ideias manualmente com os campos: Idea Title (obrigatório), Description (obrigatório), Channel Suggestion (multi-select, opcional), Reference URL (URL, opcional), Reference Files (até 5 arquivos PNG/JPEG/PDF, opcional) e Priority (Low/Medium/High/Urgent, obrigatório).
- **FR-002**: O sistema DEVE gerenciar o ciclo de vida das ideias com os seguintes status: Suggested, Approved, In Calendar, Rejected. As transições válidas são: Suggested → Approved, Suggested → Rejected, Approved → In Calendar, Approved → Archived, Rejected → Suggested (Restore).
- **FR-003**: O sistema DEVE exibir as ações disponíveis para cada status: Suggested (Aprovar, Rejeitar, Editar), Approved (Incluir no Calendário, Arquivar), Rejected (Restaurar).
- **FR-004**: O sistema DEVE exibir a listagem de ideias com informações de título, status, prioridade, data de criação e canais sugeridos.
- **FR-005**: O sistema DEVE permitir filtrar ideias por status, prioridade e canal sugerido.
- **FR-006**: O sistema DEVE permitir busca por texto no título e descrição das ideias.
- **FR-007**: Na tela de geração de post/imagem para agendamento, o sistema DEVE exibir um botão "Buscar do Idea Bank" que abre um seletor de ideias.
- **FR-008**: O seletor de ideias DEVE listar apenas ideias com status "Approved" por padrão, com opção de visualizar "In Calendar".
- **FR-009**: Ao selecionar uma ideia no seletor, o sistema DEVE carregar automaticamente o título, descrição e canais sugeridos como contexto/template para a IA que irá gerar o post.
- **FR-010**: Os arquivos de referência da ideia selecionada DEVEM ser disponibilizados como referência visual para a geração.
- **FR-011**: O usuário DEVE poder limpar a seleção de template e voltar ao formulário padrão de geração.
- **FR-012**: O sistema DEVE validar que o título da ideia é obrigatório antes de salvar.
- **FR-013**: O sistema DEVE bloquear upload de mais de 5 arquivos por ideia e informar o limite ao usuário.

### Key Entities

- **Idea (Ideia)**: Representa uma ideia de conteúdo criada pelo usuário. Atributos principais: título, descrição, status, prioridade, canais sugeridos, URL de referência, arquivos de referência, data de criação, data de atualização, workspace/organização.
- **IdeaStatus**: Enum com os valores: Suggested, Approved, In Calendar, Rejected, Archived.
- **IdeaPriority**: Enum com os valores: Low, Medium, High, Urgent.
- **IdeaReferenceFile**: Arquivo associado a uma ideia (imagem ou PDF). Atributos: nome, tipo, tamanho, URL de acesso.
- **ContentGenerationContext**: Contexto de geração de post montado a partir de uma ideia selecionada. Contém: título da ideia, descrição, canais sugeridos, arquivos de referência, idea_id de origem.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: O usuário consegue criar uma ideia no Idea Bank em menos de 2 minutos preenchendo apenas os campos obrigatórios.
- **SC-002**: O usuário consegue selecionar uma ideia como template para a IA em no máximo 3 cliques a partir da tela de geração de post.
- **SC-003**: 100% das ideias com status "Approved" aparecem no seletor de template da tela de geração.
- **SC-004**: O contexto da ideia selecionada é carregado nos campos de geração em menos de 1 segundo após a seleção.
- **SC-005**: O sistema preserva corretamente o status das ideias após atualização, sem perda de dados.
- **SC-006**: Ao filtrar por status no Idea Bank, apenas ideias do status selecionado são exibidas (100% de precisão).

## Assumptions

- O Idea Bank é scoped por workspace — cada workspace tem seu próprio banco de ideias, sem compartilhamento entre organizações.
- Ideias com status "In Calendar" NÃO aparecem no seletor de template por padrão (já foram aproveitadas), mas podem ser filtradas e reutilizadas se o usuário quiser.
- A integração do template com a IA consiste em pré-popular os campos de contexto da geração — não há chamada à IA no momento da seleção da ideia, apenas quando o usuário confirma a geração.
- O upload de arquivos de referência segue a infraestrutura de storage já existente no projeto (S3 ou equivalente).
- A funcionalidade de geração de imagem/post para agendamento já existe ou está sendo desenvolvida em paralelo — esta feature adiciona apenas o botão de integração com o Idea Bank nessa tela.
- Apenas usuários com papel Owner, Manager ou Collaborator podem criar/editar ideias. Viewers têm apenas leitura.
- A busca por texto é case-insensitive e aplicada ao título e à descrição da ideia.
