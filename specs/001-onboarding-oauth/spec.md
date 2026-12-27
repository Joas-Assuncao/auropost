# Feature Specification: Onboarding & OAuth — Pipelit

**Feature Branch**: `001-onboarding-oauth`
**Created**: 2026-04-18
**Status**: Draft

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Cadastro e início do onboarding (Priority: P1)

Um novo visitante acessa a Pipelit e cria sua conta, sendo direcionado imediatamente ao fluxo de onboarding sem precisar executar nenhuma configuração manual adicional.

**Why this priority**: Sem cadastro, nenhum outro fluxo é acessível. É o ponto de entrada absoluto do produto.

**Independent Test**: Basta que o usuário consiga criar uma conta via Google ou e-mail/senha e visualizar a tela inicial do onboarding para que este fluxo seja validado de ponta a ponta.

**Acceptance Scenarios**:

1. **Given** um visitante sem conta, **When** ele clica em "Entrar com Google" e autoriza o acesso, **Then** sua conta é criada automaticamente, um workspace é provisionado em background, e ele é redirecionado para a Etapa 1 do onboarding.
2. **Given** um visitante sem conta, **When** ele preenche e-mail e senha válidos no formulário de cadastro, **Then** sua conta é criada, um workspace é provisionado, e ele é redirecionado para a Etapa 1 do onboarding.
3. **Given** um usuário existente com onboarding incompleto, **When** ele faz login, **Then** é redirecionado para a etapa em que parou, com todos os dados preenchidos anteriormente preservados.
4. **Given** um visitante, **When** tenta cadastrar com um e-mail já existente, **Then** recebe mensagem clara orientando a fazer login em vez de cadastrar.

---

### User Story 2 — Etapa 1: Conta e Marca (Priority: P1)

O usuário informa os dados básicos da sua empresa/marca, incluindo nome, setor, fuso horário, logo e links de presença digital.

**Why this priority**: Esses dados são a base de todo o restante do onboarding. Sem eles, as etapas seguintes não podem ser personalizadas.

**Independent Test**: Pode ser testado de forma independente verificando se os dados são salvos corretamente e se a análise em background é disparada quando site/Instagram são fornecidos.

**Acceptance Scenarios**:

1. **Given** o usuário na Etapa 1, **When** preenche nome da empresa e setor e avança, **Then** os dados são salvos e ele acessa a Etapa 2.
2. **Given** o usuário informa a URL do site e/ou Instagram, **When** avança para a Etapa 2, **Then** a análise automática dos canais é iniciada em background sem bloquear o progresso.
3. **Given** o usuário faz upload de logo, **When** o arquivo é PNG, JPEG ou SVG e tem até 5 MB, **Then** a imagem é aceita e exibida como preview.
4. **Given** o usuário faz upload de logo com arquivo maior que 5 MB, **When** tenta confirmar, **Then** recebe mensagem clara sobre o limite de tamanho.
5. **Given** campos obrigatórios (nome da empresa, setor, fuso horário) não preenchidos, **When** o usuário tenta avançar, **Then** os campos são destacados e o avanço é bloqueado.
6. **Given** o fuso horário do navegador é detectado, **When** a etapa é carregada, **Then** o campo de fuso horário é pré-preenchido automaticamente.

---

### User Story 3 — Etapa 2: Brand DNA (Priority: P2)

O usuário revisa e complementa as informações de identidade da marca que a plataforma extraiu automaticamente dos canais analisados.

**Why this priority**: Define o "DNA" que a IA usará para gerar todos os conteúdos futuros. Quanto mais completo, mais preciso o resultado.

**Independent Test**: Pode ser testado verificando se os campos são exibidos com/sem pré-preenchimento da IA e se o usuário consegue editar e salvar cada campo individualmente.

**Acceptance Scenarios**:

1. **Given** a análise automática foi concluída antes do usuário chegar à Etapa 2, **When** a etapa é carregada, **Then** os campos pré-preenchidos pela IA são exibidos com indicação visual clara (ex.: ícone ou badge "gerado pela IA").
2. **Given** a análise ainda está em andamento quando o usuário chega à Etapa 2, **When** a etapa é carregada, **Then** é exibido um estado "analisando" com opção de preencher manualmente ou aguardar.
3. **Given** o usuário edita um campo pré-preenchido pela IA, **When** salva a alteração, **Then** o campo perde a indicação "gerado pela IA" e passa a mostrar "editado por você".
4. **Given** o usuário preenche tom de voz, estilo visual, paleta de cores, vocabulário aprovado, termos proibidos e concorrentes, **When** avança, **Then** todos os dados são persistidos corretamente.
5. **Given** o usuário seleciona múltiplos tons de voz, **When** salva, **Then** todas as seleções são preservadas.

---

### User Story 4 — Etapa 3: Público-Alvo (Priority: P2)

A plataforma sugere até 3 personas com base nos dados coletados nas etapas anteriores. O usuário valida, edita ou cria novas personas.

**Why this priority**: As personas direcionam o tom e conteúdo de todas as peças geradas pela IA.

**Independent Test**: Pode ser testado verificando se ao menos uma persona pode ser salva e se as sugestões automáticas são coerentes com os dados da marca.

**Acceptance Scenarios**:

1. **Given** dados de marca preenchidos, **When** o usuário chega à Etapa 3, **Then** a plataforma exibe de 1 a 3 personas sugeridas automaticamente.
2. **Given** uma persona sugerida, **When** o usuário edita qualquer campo (nome, descrição, faixa etária, canais, dores), **Then** as alterações são salvas.
3. **Given** o usuário deseja adicionar uma persona não sugerida, **When** clica em "Nova persona", **Then** um formulário em branco é exibido.
4. **Given** o usuário remove todas as personas sugeridas sem adicionar nenhuma, **When** tenta avançar, **Then** recebe mensagem solicitando pelo menos uma persona antes de continuar.
5. **Given** ao menos uma persona definida, **When** o usuário avança, **Then** é encaminhado para a Etapa 4.

---

### User Story 5 — Etapa 4: Conexão de Canais (Priority: P2)

O usuário conecta os canais sociais onde seu conteúdo será publicado. A conexão usa o login nativo de cada rede social.

**Why this priority**: Canais conectados habilitam a geração da primeira entrega demo personalizada e a publicação futura de conteúdo.

**Independent Test**: Pode ser testado conectando ao menos um canal e verificando se o status muda para "conectado" após o retorno do fluxo de autenticação da rede social.

**Acceptance Scenarios**:

1. **Given** o usuário na Etapa 4, **When** clica em "Conectar" em um canal (Instagram, Facebook, LinkedIn, X ou TikTok), **Then** é redirecionado para o login nativo da rede social e retorna à plataforma após autorizar.
2. **Given** autorização bem-sucedida, **When** o usuário retorna à plataforma, **Then** o card do canal mostra status "Conectado".
3. **Given** falha na autenticação com a rede social, **When** o usuário retorna à plataforma, **Then** mensagem clara de erro é exibida com opção de tentar novamente.
4. **Given** o usuário não quiser conectar nenhum canal agora, **When** clica em "Pular por agora", **Then** avança para a Etapa 5 com aviso de que a demo será gerada sem personalização de canal específico.
5. **Given** canais conectados, **When** o usuário conclui o onboarding, **Then** as conexões permanecem ativas e acessíveis em Configurações.

---

### User Story 6 — Etapa 5: Primeira Entrega Demo (Priority: P3)

A plataforma gera 3 peças de conteúdo de amostra personalizadas para a marca. O usuário visualiza, aprova, edita ou solicita regeneração.

**Why this priority**: É o "momento uau" do onboarding — a prova de valor que mostra ao cliente o que a IA é capaz de criar para a sua marca.

**Independent Test**: Pode ser testado verificando se as 3 peças são geradas ao final do onboarding e se o usuário consegue interagir com cada uma delas.

**Acceptance Scenarios**:

1. **Given** conclusão das etapas anteriores, **When** o usuário avança para a Etapa 5, **Then** é exibida uma tela de loading com mensagens de progresso (ex.: "Estudando sua marca", "Escrevendo as primeiras peças", "Gerando criativos").
2. **Given** geração concluída, **When** as peças são exibidas, **Then** o usuário vê um post de feed, um story e uma legenda/copy com preview multicanal.
3. **Given** o usuário aprova uma peça, **When** clica em "Aprovar", **Then** a peça é marcada como aprovada e salva no pipeline de conteúdo.
4. **Given** o usuário não gostou de uma peça, **When** clica em "Regenerar", **Then** uma nova versão é gerada mantendo o estilo da marca.
5. **Given** geração concluída, **When** o usuário visualiza o painel de Brand Voice Score, **Then** o indicador exibe aproximadamente 35%.
6. **Given** o usuário fecha a aba durante a geração, **When** a geração é concluída, **Then** recebe notificação por e-mail com link para retornar e visualizar as peças.
7. **Given** o usuário conclui a visualização, **When** clica em "Ir para o Dashboard", **Then** é redirecionado ao painel principal da plataforma.

---

### User Story 7 — Fluxo de navegação e progresso (Priority: P1)

O usuário pode acompanhar seu progresso no onboarding, voltar a etapas anteriores para editar respostas e retomar de onde parou em qualquer momento.

**Why this priority**: Garante que o onboarding seja completável mesmo por usuários que precisam pausar ou corrigir informações.

**Independent Test**: Pode ser testado navegando entre etapas, fechando o navegador e reabrindo, e verificando se o estado é preservado.

**Acceptance Scenarios**:

1. **Given** o usuário em qualquer etapa, **When** visualiza a tela, **Then** o indicador de progresso exibe a etapa atual, o total de etapas e o tempo estimado restante.
2. **Given** o usuário na Etapa 3 ou posterior, **When** clica em "Voltar", **Then** retorna à etapa anterior com todos os dados preservados.
3. **Given** o usuário fecha o navegador no meio do onboarding, **When** retorna e faz login, **Then** é levado automaticamente para a etapa em que parou com os dados salvos.
4. **Given** o usuário conclui uma etapa, **When** avança, **Then** o progresso é salvo automaticamente sem necessidade de ação explícita.

---

### Edge Cases

- O que acontece quando a URL do site informada está fora do ar ou retorna erro durante a análise em background?
- Como o sistema se comporta se o usuário revoga a permissão do Google mid-session?
- O que ocorre se a geração da demo falhar completamente (ex.: timeout da IA)?
- Como tratar o caso de um usuário que inicia o onboarding, mas nunca o conclui — quantas vezes o e-mail de retorno é enviado?
- O que acontece se dois usuários da mesma organização tentarem criar workspaces separados com o mesmo domínio de e-mail?

---

## Requirements *(mandatory)*

### Functional Requirements

**Autenticação e Acesso**

- **FR-001**: O sistema DEVE permitir criação de conta via provedor de identidade Google com fluxo OAuth delegado ao Google.
- **FR-002**: O sistema DEVE permitir criação de conta via e-mail e senha com validação de formato de e-mail.
- **FR-003**: O sistema DEVE criar e provisionar um workspace de empresa automaticamente após o primeiro login, sem intervenção do usuário.
- **FR-004**: O sistema DEVE redirecionar usuários com onboarding incompleto para a etapa em que pararam ao fazer login.

**Fluxo e Progresso**

- **FR-005**: O sistema DEVE exibir indicador de progresso visível em todas as etapas, mostrando etapa atual, total de etapas e tempo estimado restante.
- **FR-006**: O sistema DEVE salvar automaticamente o progresso ao concluir cada etapa, sem necessidade de ação explícita do usuário.
- **FR-007**: O sistema DEVE permitir que o usuário volte a etapas anteriores para revisar ou editar respostas antes de finalizar o onboarding.
- **FR-008**: O sistema DEVE suportar os idiomas português, inglês e espanhol, com detecção automática pelo navegador e opção de troca manual.

**Etapa 1 — Conta e Marca**

- **FR-009**: O sistema DEVE coletar: nome da empresa/marca (obrigatório), setor de atuação (obrigatório), fuso horário (obrigatório, pré-preenchido pelo navegador), logo (opcional, PNG/JPEG/SVG até 5 MB), URL do site (opcional), URL do Instagram (opcional) e descrição livre (opcional).
- **FR-010**: O sistema DEVE iniciar análise automática em background dos canais informados (site/Instagram) ao avançar da Etapa 1, sem bloquear o progresso do usuário.
- **FR-011**: O sistema DEVE fornecer feedback visual de progresso durante o upload da logo.

**Etapa 2 — Brand DNA**

- **FR-012**: O sistema DEVE exibir os dados extraídos automaticamente com indicação visual clara diferenciando campos gerados pela IA de campos preenchidos pelo usuário.
- **FR-013**: O sistema DEVE exibir estado "analisando" caso a extração automática ainda não tenha concluído quando o usuário chegar à Etapa 2, oferecendo opção de preencher manualmente.
- **FR-014**: O sistema DEVE permitir ao usuário definir: tom de voz (seleção múltipla + texto livre), paleta de até 6 cores (seletor hexadecimal), estilo visual (seleção única), vocabulário aprovado (tags), termos proibidos (tags), concorrentes (tags) e posicionamento da marca (texto longo editável).

**Etapa 3 — Público-Alvo**

- **FR-015**: O sistema DEVE gerar automaticamente de 1 a 3 sugestões de personas com base nos dados das etapas anteriores.
- **FR-016**: O sistema DEVE exigir ao menos uma persona definida para concluir a etapa.
- **FR-017**: O sistema DEVE permitir ao usuário adicionar, editar e remover personas livremente.

**Etapa 4 — Canais**

- **FR-018**: O sistema DEVE apresentar os canais Instagram, Facebook, LinkedIn, X (Twitter) e TikTok como cards com status de conexão visível.
- **FR-019**: A conexão de cada canal DEVE ocorrer via fluxo de autenticação delegada à própria rede social, sem que credenciais sejam expostas na plataforma.
- **FR-020**: O sistema DEVE exibir mensagem de erro clara e botão de nova tentativa em caso de falha na conexão de canal.
- **FR-021**: O usuário NÃO DEVE ser obrigado a conectar canais para avançar, mas DEVE ser informado das implicações de pular esta etapa.

**Etapa 5 — Primeira Entrega Demo**

- **FR-022**: O sistema DEVE gerar automaticamente 3 peças de amostra: 1 post de feed, 1 story e 1 legenda/copy isolada.
- **FR-023**: O sistema DEVE exibir tela de loading com mensagens de progresso durante a geração das peças.
- **FR-024**: O sistema DEVE permitir ao usuário aprovar, editar ou solicitar regeneração de cada peça individualmente.
- **FR-025**: O sistema DEVE exibir o Brand Voice Score com valor inicial de aproximadamente 35% após o onboarding completo.
- **FR-026**: O sistema DEVE enviar notificação por e-mail ao usuário quando a geração das peças for concluída, caso ele tenha fechado a aba.

**Privacidade e Segurança**

- **FR-027**: Credenciais de canais conectados NUNCA devem ser expostas ao frontend; apenas tokens de acesso gerenciados pelo backend.
- **FR-028**: O usuário DEVE poder revogar a conexão de qualquer canal a qualquer momento após o onboarding.
- **FR-029**: O usuário DEVE poder exportar e/ou solicitar exclusão dos dados coletados no onboarding.

**Observabilidade**

- **FR-030**: O sistema DEVE registrar: taxa de conclusão por etapa, tempo médio por etapa, taxa de sucesso de conexão por canal e proporção de campos aceitos vs. editados pelo usuário em relação ao pré-preenchimento da IA.

---

### Key Entities

- **Usuário**: Pessoa que acessa a plataforma. Atributos: e-mail, método de autenticação, idioma preferido, status do onboarding (etapa atual).
- **Workspace**: Entidade da empresa criada automaticamente no primeiro login. Associada a um ou mais usuários. Armazena todos os dados coletados no onboarding.
- **Marca**: Identidade da empresa. Atributos: nome, logo, setor, fuso horário, descrição, URLs (site, Instagram).
- **Brand DNA**: Conjunto de dados de identidade visual e verbal da marca. Atributos: tom de voz, paleta de cores, estilo visual, vocabulário aprovado, termos proibidos, concorrentes, posicionamento.
- **Persona**: Representação do público-alvo. Atributos: nome, descrição, faixa etária, canais preferidos, dores/pain points. Associada ao Workspace.
- **Canal Social**: Rede social conectada. Atributos: plataforma (Instagram/Facebook/LinkedIn/X/TikTok), status de conexão, token de acesso (armazenado com segurança no backend).
- **Peça de Conteúdo**: Conteúdo gerado pela IA. Atributos: tipo (post/story/copy), conteúdo, status (rascunho/aprovado/regenerado), versão.
- **Brand Voice Score**: Indicador numérico (0–100%) que representa o quanto a IA conhece a marca. Inicia em ~35% após onboarding completo.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 80% dos novos usuários concluem todas as 5 etapas do onboarding em até 15 minutos.
- **SC-002**: 95% dos usuários que iniciam o cadastro conseguem criar conta com sucesso (via Google ou e-mail/senha) na primeira tentativa.
- **SC-003**: 100% dos usuários que pausam o onboarding e retornam encontram seus dados preservados exatamente onde pararam.
- **SC-004**: A análise automática de site/Instagram não atrasa o progresso do usuário — 100% dos casos a tela da Etapa 2 carrega em menos de 3 segundos independentemente do status da análise.
- **SC-005**: 70% dos usuários conectam ao menos um canal social durante o onboarding.
- **SC-006**: As 3 peças da demo são exibidas em até 5 minutos após o início da geração em 90% dos casos.
- **SC-007**: Taxa de erro em conexão de canais sociais inferior a 5% (excluindo erros por recusa do usuário na rede social).
- **SC-008**: O onboarding funciona sem degradação em português, inglês e espanhol, verificado por checklist de tradução completa.
- **SC-009**: O fluxo completo funciona em dispositivos mobile com tela a partir de 375px de largura sem perda de funcionalidade.
- **SC-010**: Upload de logo processa arquivos de até 5 MB com feedback de progresso exibido em 100% das tentativas.

---

## Assumptions

- Usuários têm conexão à internet estável durante o onboarding; fluxos offline não são suportados nesta versão.
- Cada usuário tem exatamente um workspace no MVP — multitenancy avançado (múltiplas empresas por usuário) está fora do escopo.
- A análise automática de site/Instagram opera sobre conteúdo publicamente acessível; conteúdo protegido por login é ignorado sem erro.
- O Brand Voice Score de ~35% após o onboarding é um valor calculado com base nos campos preenchidos — não requer aprovação ou publicação de conteúdo.
- A geração das personas sugeridas ocorre com base apenas nos dados informados nas Etapas 1 e 2; não há chamada a APIs externas de enriquecimento de dados de audiência nesta versão.
- Notificações por e-mail utilizam o endereço cadastrado no momento do signup; não há gestão de múltiplos e-mails de contato.
- O dashboard principal e os demais módulos do produto (pipeline de conteúdo, agendamento, publicação, Competitor Watch etc.) são construídos em etapas separadas — o onboarding apenas estrutura os dados para eles.
- Billing e gestão de planos estão fora do escopo desta feature.
- Credenciais de canais sociais são tokens de acesso com escopo limitado (leitura de perfil e publicação), não senhas. A revogação pode ser feita tanto pela plataforma quanto diretamente na rede social.
