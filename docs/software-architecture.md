# Arquitetura de Software - Auropost

> **Documento otimizado para contexto de LLMs**: Este documento define as diretrizes obrigatórias de arquitetura para este projeto. Siga rigorosamente cada seção ao desenvolver novas features.

---

## RESUMO EXECUTIVO (TL;DR)

```
ARQUITETURA: Monorepo com Backend Serverless + Frontend SPA

── BACKEND ──────────────────────────────────────────────────
  Runtime:       Python 3.12
  Framework:     Python puro + DI customizado (zero FastAPI) — cold start < 1s
  Deploy:        AWS Lambda + API Gateway + CloudFront
  Banco:         PostgreSQL (Neon Serverless) + pgvector
  Testes:        Pytest

── FRONTEND ──────────────────────────────────────────────────
  Framework:     ViteJS + React 19 + TypeScript
  Padrão UI:     MVVM adaptado para React
  UI:            React 19 + TailwindCSS v4 + Shadcn UI (Base UI)
  Estado:        React Query (TanStack Query) para server state
  Roteamento:    TanStack Router
  Auth:          AWS Cognito (email/senha + Google OAuth) via @aws-amplify/auth
  Formulários:   React Hook Form + Zod
  API Client:    Axios com interceptors
  Deploy:        S3 + CloudFront
  Testes:        Vitest + React Testing Library
  i18n:          react-i18next

── CI/CD ─────────────────────────────────────────────────────
  Plataforma:    GitHub Actions
  Pipeline:      Testes → Build → Deploy (backend e frontend)

── QUALIDADE ─────────────────────────────────────────────────
  Linting:       ESLint (frontend) + Ruff (backend)
  Formatação:    Prettier (frontend)
  Consistência:  EditorConfig (compartilhado)

── ESTRUTURA DO REPOSITÓRIO ──────────────────────────────────
  /
  ├── backend/   # Lambdas Python puro (src/) + legacy FastAPI (functions/)
  ├── frontend/  # SPA Vite + React + TypeScript
  └── .github/   # Workflows CI/CD

── PADRÃO MVVM (frontend) ────────────────────────────────────
  ├── index.tsx  # ViewModel - conecta Model e View
  ├── model.ts   # Model - lógica de negócio, formulários, API
  ├── view.tsx   # View - UI pura, apenas apresentação
  └── schema.ts  # Schema - validação Zod

── CODING GUIDELINES ─────────────────────────────────────────
  Frontend:
  ├── Never use `any`. Almost never use `as`.
  ├── Always use named exports
  ├── Prefer async/await over .then()
  ├── kebab-case for file names
  ├── Keep components pure
  ├── Use React Query for data fetching (NOT useEffect)
  └── Use react-i18next for ALL user-facing strings (en, pt, es)

  Backend:
  ├── Uma Lambda por endpoint HTTP
  ├── Python puro — sem FastAPI/Mangum (cold start < 1s)
  ├── DI via Registry customizado + @injectable
  ├── Controller/UseCase/Repository/Gateway (Clean Architecture)
  ├── snake_case para nomes de arquivos e funções
  ├── Type hints obrigatórios
  └── Pydantic v2 para validação de entrada/saída
```

---

## 1. VISÃO GERAL DA ARQUITETURA

### 1.1 Diagrama de Alto Nível (Infraestrutura AWS)

```
┌──────────────────────────────────────────────────────────────────────┐
│                             CLIENTE                                  │
│                          (Navegador Web)                             │
└───────────────────┬──────────────────────────┬───────────────────────┘
                    │                          │
                    ▼ (assets estáticos)        ▼ (chamadas REST)
┌───────────────────────────┐    ┌─────────────────────────────────────┐
│        CloudFront         │    │             CloudFront              │
│    (CDN do Frontend)      │    │          (CDN da API)               │
└───────────┬───────────────┘    └──────────────────┬──────────────────┘
            │                                        │
            ▼                                        ▼
┌───────────────────────┐          ┌──────────────────────────────────┐
│  S3 Bucket            │          │          API Gateway             │
│  (SPA estática)       │          │  /endpoint → Lambda handler      │
└───────────────────────┘          └──────────────┬───────────────────┘
                                                   │
                           ┌───────────────────────┼────────────────────┐
                           │                       │                    │
                           ▼                       ▼                    ▼
              ┌─────────────────────┐  ┌─────────────────────┐  ...
              │  Lambda: POST /xyz  │  │  Lambda: GET /abc   │
              │  (FastAPI handler)  │  │  (FastAPI handler)  │
              └──────────┬──────────┘  └──────────┬──────────┘
                         │                        │
                         └────────────┬───────────┘
                                      ▼
                         ┌────────────────────────┐
                         │  PostgreSQL (Neon)     │
                         │  + pgvector            │
                         └────────────────────────┘
```

### 1.2 Diagrama de Camadas — Frontend (MVVM)

```
┌─────────────────────────────────────────────────────────────────┐
│                         UI LAYER                                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  pages/               components/                        │   │
│  │  (Route Pages)        (Reusable UI Components)           │   │
│  │                                                          │   │
│  │  ┌─────────────────────────────────────────────────────┐ │   │
│  │  │  MVVM Feature Structure                             │ │   │
│  │  │  ├── index.tsx (ViewModel)                          │ │   │
│  │  │  ├── view.tsx  (View)                               │ │   │
│  │  │  ├── model.ts  (Model)                              │ │   │
│  │  │  └── schema.ts (Validation)                         │ │   │
│  │  └─────────────────────────────────────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────┘   │
│                              │                                  │
│                              ▼                                  │
├─────────────────────────────────────────────────────────────────┤
│                       APPLICATION LAYER                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │  hooks/      │  │  services/   │  │  entities/   │           │
│  │  (Custom     │  │  (API Layer) │  │  (TypeScript │           │
│  │   Hooks)     │  │              │  │   Types)     │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
│         │                 │                 │                   │
│         ▼                 ▼                 ▼                   │
├─────────────────────────────────────────────────────────────────┤
│                       SERVICE LAYER                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  services/[entity]/hooks     services/[entity]/index     |   │
│  │  (React Query Hooks)         (Axios API Client)          │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### 1.3 Estrutura de Diretórios — Monorepo

```
/                                   # Raiz do repositório
├── .github/
│   └── workflows/
│       ├── backend.yml             # CI/CD backend (test → deploy)
│       └── frontend.yml            # CI/CD frontend (test → build → deploy)
├── .editorconfig                   # Consistência de editor (compartilhado)
│
├── backend/                        # ── BACKEND ──────────────────────
│   ├── src/                        # NOVA ARQUITETURA (Python puro + DI)
│   │   ├── application/            # Controllers, UseCases, Entities, Errors
│   │   ├── infra/                  # DB (sync), Gateways, Clients, Services
│   │   ├── kernel/di/              # Registry + @injectable
│   │   ├── main/                   # Entry points Lambda + adapter + utils
│   │   └── shared/config/          # AppConfig + env.py
│   ├── functions/                  # LEGACY — Lambdas FastAPI ainda não migrados
│   │   └── [endpoint-name]/
│   │       ├── handler.py          # Entry point (FastAPI + Mangum) — LEGACY
│   │       ├── router.py           # Rotas FastAPI — LEGACY
│   │       ├── schemas.py          # Pydantic models — LEGACY
│   │       └── service.py          # Lógica de negócio — LEGACY
│   ├── shared/                     # LEGACY — Compartilhado pelos functions/ legados
│   ├── tests/                      # Testes (src/ e functions/)
│   │   ├── src/                    # Testes da nova arquitetura
│   │   │   ├── application/usecases/  # Testes unitários de usecases
│   │   │   └── main/functions/        # Testes integração de handlers
│   │   ├── functions/              # Testes legacy (FastAPI TestClient)
│   │   └── shared/
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── pytest.ini
│
└── frontend/                       # ── FRONTEND ─────────────────────
    ├── src/
    │   ├── app/                    # APPLICATION LAYER
    │   │   ├── hooks/              # Hooks reutilizáveis da aplicação
    │   │   │   ├── use-debounce.ts
    │   │   │   ├── use-local-storage.ts
    │   │   │   └── use-media-query.ts
    │   │   ├── lib/
    │   │   │   ├── cn.ts
    │   │   │   └── query-client.ts
    │   │   ├── services/           # Camada de serviços
    │   │   │   └── [entity]/
    │   │   │       ├── index.ts    # Service object (funções agrupadas)
    │   │   │       ├── get-all.ts
    │   │   │       ├── create.ts
    │   │   │       └── hooks/      # React Query hooks
    │   │   │           └── use-[entity].ts
    │   │   │   └── http-client.ts
    │   │   ├── entities/           # Interfaces de Domínio
    │   │   │   └── [entity].entity.ts
    │   │   └── routes/
    │   │       └── routes.tsx
    │   └── ui/                     # UI LAYER
    │       ├── pages/
    │       │   └── [page-name]/
    │       │       ├── index.tsx
    │       │       ├── model.tsx   # (Opcional)
    │       │       ├── view.tsx    # (Opcional)
    │       │       ├── schema.ts   # (Opcional)
    │       │       └── components/
    │       │           └── [component]/
    │       │               ├── index.tsx
    │       │               ├── view.tsx
    │       │               ├── model.ts
    │       │               └── schema.ts
    │       ├── components/         # Componentes reutilizáveis globais
    │       │   └── [component]/
    │       │       ├── index.tsx
    │       │       └── index.spec.tsx
    │       └── styles/
    │           └── globals.css
    ├── App.tsx
    ├── main.tsx
    ├── vite.config.ts
    ├── vitest.config.ts
    ├── tsconfig.json
    ├── eslint.config.ts
    ├── .prettierrc
    └── package.json
```

---

## 2. CODING GUIDELINES

### 2.1 TypeScript / JavaScript

| Regra                      | Descrição                                                                          |
| -------------------------- | ---------------------------------------------------------------------------------- | -------------------- |
| **Nunca `any`**            | Nunca usar `any`. Quase nunca usar `as`, Nunca usar `module.exports` exceto quando | realmente necessário |
| **Sempre**                 | Usar `() =>` arrow functions em describes e suit cases em testes.                  |
| **Type-safety**            | Buscar type-safety end-to-end; quanto mais cedo, melhor.                           |
| **Inferência**             | Deixar o compilador inferir tipos de resposta quando possível.                     |
| **Named exports**          | Sempre usar named exports.                                                         |
| **Evitar default exports** | Evitar default exports (exceto quando necessário).                                 |
| **Evitar barrel exports**  | Evitar barrel exports (exceto se for uma biblioteca).                              |
| **async/await**            | Preferir `async/await` sobre `.then()`.                                            |
| **Variáveis não usadas**   | Devem começar com `_` ou não existir.                                              |
| **Strings literais**       | Preferir strings literais sobre concatenação.                                      |
| **Nomes descritivos**      | Não abreviar; favorecer nomes descritivos.                                         |
| **Early-return**           | Preferir early-return sobre `if-else`.                                             |
| **Hash-lists**             | Preferir hash-lists sobre `switch-case`.                                           |

### 2.2 Convenções de Nomenclatura

| Tipo              | Convenção         | Exemplo                                                            |
| ----------------- | ----------------- | ------------------------------------------------------------------ |
| Constantes        | `SNAKE_CAPS`      | `API_BASE_URL`, `MAX_RETRIES`                                      |
| Funções/Variáveis | `camelCase`       | `getUserById`, `isLoading`                                         |
| Arquivos          | `kebab-case`      | `user-card.tsx`, `use-auth.ts`                                     |
| Componentes       | `PascalCase`      | `UserCard`, `LoginForm`                                            |
| Interfaces/Types  | `PascalCase`      | `User`, `LoginFormData`                                            |
| Hooks             | `use-kebab-case`  | `use-user`, `use-debounce`                                         |
| Export Functions  | `export function` | `export function name() {} em vez de export const name = () => {}` |

### 2.3 React

| Regra                      | Descrição                                                         |
| -------------------------- | ----------------------------------------------------------------- |
| **Componentes puros**      | Não declarar constantes/funções dentro de componentes.            |
| **Sem fetch em useEffect** | Não fazer fetch de dados dentro de `useEffect`; usar React Query. |
| **Sem magic strings**      | Nunca usar magic strings para cache tags; usar enums/factories.   |
| **Sem magic numbers**      | Nunca usar magic numbers/strings.                                 |
| **React DevTools**         | Aprender e usar React DevTools.                                   |

---

## 3. PADRÃO MVVM

### 3.1 Estrutura de Feature

Toda feature com lógica complexa (formulários, modais, cards interativos) DEVE seguir o padrão MVVM:

```
components/
└── [feature-name]/
    ├── index.tsx      # ViewModel - conecta Model e View
    ├── model.ts       # Model - lógica de negócio, hooks, API
    ├── view.tsx       # View - UI pura, apenas renderização
    └── schema.ts      # Schema - validação Zod
```

### 3.2 Model (model.ts)

O Model contém toda a lógica de negócio, gerenciamento de formulário e integração com API.

```typescript
// components/login-form/model.ts

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useLoginMutation } from "@/app/services/user/hooks/use-auth";
import { loginFormSchema, LoginFormData } from "./schema";

export function useLoginFormModel() {
  const { loginMutation } = useLoginMutation();

  const form = useForm<LoginFormData>({
    resolver: zodResolver(loginFormSchema),
    defaultValues: {
      email: "",
      password: "",
    },
  });

  const onSubmit = form.handleSubmit((data: LoginFormData) => {
    loginMutation(data);
  });

  return {
    form,
    onSubmit,
  };
}
```

### 3.3 View (view.tsx)

A View é responsável APENAS pela renderização. Recebe props e renderiza UI.

```typescript
// components/login-form/view.tsx

import { UseFormReturn } from 'react-hook-form';
import { Button } from '@/ui/components/button/button';
import { Input } from '@/ui/components/input/input';
import { LoginFormData } from './schema';

type LoginFormViewProps = ReturnType<typeof useLoginFormModel>;

export function LoginFormView({
    form,
    onSubmit,
    isLoading,
    error
}: LoginFormViewProps){
    const { register, formState: { errors, isSubmitting } } = form;

    return (
        <form onSubmit={onSubmit} className="space-y-4">
            <div>
                <Input
                    {...register('email')}
                    type="email"
                    placeholder="Email"
                    aria-invalid={!!errors.email}
                />
                {errors.email && (
                    <span className="text-red-500 text-sm">
                        {errors.email.message}
                    </span>
                )}
            </div>

            <div>
                <Input
                    {...register('password')}
                    type="password"
                    placeholder="Password"
                    aria-invalid={!!errors.password}
                />
                {errors.password && (
                    <span className="text-red-500 text-sm">
                        {errors.password.message}
                    </span>
                )}
            </div>

            <Button type="submit" disabled={isSubmitting}>
                {isLoading ? 'Loading...' : 'Login'}
            </Button>
        </form>
    );
};
```

### 3.4 ViewModel (index.tsx)

O ViewModel conecta Model e View. É o único arquivo exportado.

```typescript
// components/login-form/index.tsx

import { useLoginFormModel } from './model';
import { LoginFormView } from './view';

export function LoginForm() {
    const methods = useLoginFormModel();

    return (
        <LoginFormView {...methods}/>
    );
};
```

### 3.5 Schema (schema.ts)

Schemas Zod para validação de formulários.

```typescript
// components/login-form/schema.ts

import { z } from "zod";

export const loginFormSchema = z.object({
  email: z.string().min(1, "Email é obrigatório").email("Email inválido"),
  password: z
    .string()
    .min(1, "Senha é obrigatória")
    .min(6, "Senha deve ter no mínimo 6 caracteres"),
});

export type LoginFormData = z.infer<typeof loginFormSchema>;
```

---

## 4. SERVICES LAYER

### 4.1 Axios Instance

```typescript
// app/services/http-client.ts

import axios, { AxiosError, InternalAxiosRequestConfig } from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL;

export const httpClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

// Request interceptor
axiosInstance.interceptors.request.use(
  async (config: InternalAxiosRequestConfig) => {
    const { tokens } = await fetchAuthSession();
    const idToken = tokens?.idToken?.toString();
    if (idToken) {
      config.headers.Authorization = `Bearer ${idToken}`;
    }
    return config;
  },
  (error: AxiosError) => Promise.reject(error),
);
```

### 4.2 API Client

```typescript
// app/services/user/index.ts

import { httpClient } from '@app/services/http-client';
import { User, CreateUserInput, UpdateUserInput } from '@app/entities/user.entity';
import { getAll } from './get-all';
import { getById } from './get-by-id';
import { create } from './create';
import { update } from './update';
import { delete } from './delete';

export const userService = {
    getAll,
    getById,
    create,
    update,
    delete,
};
```

### 4.2.1 Entity API Function

```typescript
// app/services/user/get-all
import { httpClient } from "@app/services/http-client";
import { IUser } from "@app/entities/user.entity";

export interface IGetAllUsersResponse extends IPagination<IUser> {}

export function getAll() {
  const { data } = await httpClient.get<IGetAllUsersResponse>("/users");

  return data;
}
```

### 4.2.2 Entity API Function (With Filters)

```typescript
// app/services/user/get-all
import { IStudent } from "@app/entities/Student";
import { IPagination } from "@/interfaces/pagination.interface";
import { httpClient } from "@services/http-client";
import { formatQueryParams } from "@/utils/formatters";
import { IUser } from "@app/entities/user.entity";

export interface IGetAllUsersParams {
  query?: string;
  page?: number;
  size?: number;
}

export interface IGetAllUsersResponse extends IPagination<IUser> {}

export async function getAll(filters?: IGetAllUsersParams) {
  const params = formatQueryParams(filters);

  const { data } = await httpClient.get<IGetAllUsersResponse>(
    `/users${params}`,
  );

  return data;
}
```

### 4.3 Query Keys

```typescript
// app/services/user/hooks/query-keys.ts

export const QUERY_KEYS = {
  USERS: {
    all: ["users"] as const,
    detail: (id: string) => ["users", id] as const,
    list: (filters: object) => ["users", "list", filters] as const,
  },
  AUTH: {
    user: ["auth", "user"] as const,
  },
} as const;
```

### 4.4 React Query Hooks

```typescript
// app/services/user/hooks/use-users.ts

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { usersService } from "@/services/user";
import { QUERY_KEYS } from "@/services/query-keys";
import { CreateUserInput, UpdateUserInput } from "@/app/entities/user.entity";

export function useUsers() {
  const { data, isLoading } = useQuery({
    queryKey: QUERY_KEYS.USERS.all,
    queryFn: usersService.getAll,
  });

  return {
    users: data ?? [],
    isLoading,
  };
}

interface IUseUserParams {
  userId?: string;
}

export function useUser({ userId }: IUseUserParams) {
  const { data, isLoading } = useQuery({
    queryKey: QUERY_KEYS.USERS.detail(userId),
    queryFn: () => usersService.getById(userId),
    enabled: !!userId,
  });

  return {
    user: data,
    isLoading,
  };
}

import { queryClient } from "@app/lib/query-client";

export function useCreateUser() {
  const { mutateAsync, isPending } = useMutation({
    mutationFn: (data: CreateUserInput) => usersService.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.USERS.all });
    },
  });

  return {
    createUser: mutateAsync,
    isPending,
  };
}

export function useUpdateUser() {
  const { mutateAsync, isPending } = useMutation({
    mutationFn: (data: UpdateUserInput) => usersService.update(data),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.USERS.all });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.USERS.detail(id) });
    },
  });

  return {
    updateUser: mutateAsync,
    isPending,
  };
}

export function useDeleteUser() {
  const { mutateAsync, isPending } = useMutation({
    mutationFn: (id: string) => usersService.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.USERS.all });
    },
  });

  return {
    deleteUser: mutateAsync,
    isPending,
  };
}
```

---

## 5. ENTITIES LAYER

### 5.1 Estrutura de Entity

```typescript
// app/entities/user.entity.ts

export interface IUser {
  id: string;
  email: string;
  name: string;
  role: UserRole;
  createdAt: string;
  updatedAt: string;
}

export type UserRole = "admin" | "user" | "guest";
```

### 5.2 API Response Types

```typescript
// app/interfaces/api-response.interface.ts

export type ApiResponse<T> = {
  data: T;
  message: string;
  success: boolean;
};

export type PaginatedResponse<T> = {
  data: T[];
  total: number;
  page: number;
  limit: number;
  totalPages: number;
};

export type ApiError = {
  message: string;
  code: string;
  status: number;
};
```

---

## 6. UI COMPONENTS

### 6.1 Estrutura de Componente Reutilizável

```typescript
// ui/components/button/index.tsx
import { ButtonHTMLAttributes } from 'react';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '@/lib/utils';

const buttonVariants = cva(
    'inline-flex items-center justify-center rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50',
    {
        variants: {
            variant: {
                default: 'bg-primary text-primary-foreground hover:bg-primary/90',
                destructive: 'bg-destructive text-destructive-foreground hover:bg-destructive/90',
                outline: 'border border-input hover:bg-accent hover:text-accent-foreground',
                secondary: 'bg-secondary text-secondary-foreground hover:bg-secondary/80',
                ghost: 'hover:bg-accent hover:text-accent-foreground',
                link: 'underline-offset-4 hover:underline text-primary',
            },
            size: {
                default: 'h-10 px-4 py-2',
                sm: 'h-9 rounded-md px-3',
                lg: 'h-11 rounded-md px-8',
                icon: 'h-10 w-10',
            },
        },
        defaultVariants: {
            variant: 'default',
            size: 'default',
        },
    }
);

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> &
    VariantProps<typeof buttonVariants>;

export function Button(({ className, variant, size, ...props }, ref) {
        return (
            <button
                className={cn(buttonVariants({ variant, size, className }))}
                ref={ref}
                {...props}
            />
        );
    }
);

```

### 6.2 Regras para Componentes

| Regra                 | Descrição                                                                |
| --------------------- | ------------------------------------------------------------------------ |
| **Componentes puros** | Não declarar funções/constantes dentro do componente.                    |
| **Props tipadas**     | Sempre tipar props explicitamente.                                       |
| **forwardRef**        | Não usar quando o componente pode receber ref. (React 19 já tem suporte) |
| **cn utility**        | Usar para merge de classes Tailwind.                                     |
| **cva**               | Usar para variantes de estilos (Se necessário).                          |
| **Reuso obrigatório** | Antes de criar UI/lógica nova, verificar se já existe componente/hook reutilizável. |
| **Sem duplicação**    | Campos de formulário usados em mais de uma tela DEVEM ser extraídos para `frontend/src/ui/components/`. |

### 6.2.1 Regra de Componentização (obrigatório)

Nunca duplicar markup ou lógica de campos entre páginas diferentes. Sempre extrair em componente compartilhado parametrizado pelo `form` (react-hook-form).

**Quando extrair:**
- O mesmo campo/bloco de UI aparece em ≥ 2 páginas (ex.: campos de Brand DNA no onboarding e na edição de workspace).
- Um componente interno de uma página começa a ser importado por outra página.

**Como extrair:**
1. Criar em `frontend/src/ui/components/<nome>/index.tsx`
2. Receber `form` (ou props atômicas) — nunca acoplar ao model de uma página específica
3. Props opcionais para comportamentos exclusivos de uma tela (ex.: `showAiBadges` no onboarding)

### 6.3 Convenção de Cursor (obrigatório)

Todo elemento interativo **deve** declarar o cursor correto via Tailwind:

| Estado   | Classe Tailwind        | Elementos                                          |
| -------- | ---------------------- | -------------------------------------------------- |
| Enabled  | `cursor-pointer`       | `<button>`, `<a>`, cards clicáveis, `<select>`     |
| Disabled | `disabled:cursor-not-allowed` | qualquer elemento com `disabled`            |

O componente compartilhado [`Button`](../../frontend/src/ui/components/button/index.tsx) já encapsula ambos os estados — prefira-o sobre `<button>` raw sempre que possível. Para elementos que precisam permanecer raw (cards, anchors estilizados como botão, selects nativos), inclua as classes explicitamente.

> **Motivo**: Tailwind preflight força `cursor: default` em `<button>`, anulando o padrão do browser. Sem `cursor-pointer` explícito, o usuário não recebe feedback visual de que o elemento é clicável. `disabled:pointer-events-none` **não deve** ser usado em conjunto com `disabled:cursor-not-allowed`, pois suprime o evento de ponteiro e impede que o cursor mude.

---

## 7. PAGES (ROTAS)

### 7.1 Estrutura de Page

```typescript
// ui/pages/users/index.tsx

import { useUsers } from '@/app/services/user/hooks/use-users';
import { UserCard } from './components/user-card';
import { CreateUserModal } from './components/create-user-modal';

export function UsersPage() {
    const { data: users, isLoading, error } = useUsers();

    if (isLoading) {
        return <div>Loading...</div>;
    }

    if (error) {
        return <div>Error: {error.message}</div>;
    }

    return (
        <div className="container mx-auto py-8">
            <div className="flex justify-between items-center mb-6">
                <h1 className="text-2xl font-bold">Users</h1>
                <CreateUserModal />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {users?.map((user) => (
                    <UserCard key={user.id} user={user} />
                ))}
            </div>
        </div>
    );
};
```

### 7.2 Componentes Específicos de Página

Componentes usados apenas em uma página ficam em `components/`:

```
ui/pages/users/
├── index.tsx
├── model.tsx (se necessário)
├── view.tsx
├── schema.ts (se necessário)
└── components/
    ├── user-card/
    │   ├── index.tsx
    │   ├── view.tsx
    │   ├── model.ts
    │   └── schema.ts
    └── create-user-modal/
        ├── index.tsx
        ├── view.tsx
        ├── model.ts
        └── schema.ts
```

---

## 8. HOOKS

### 8.1 Custom Hooks da Aplicação

```typescript
// app/hooks/use-debounce.ts

import { useState, useEffect } from "react";

export function useDebounce<T>(value: T, delay: number): T {
  const [debouncedValue, setDebouncedValue] = useState<T>(value);

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    return () => {
      clearTimeout(handler);
    };
  }, [value, delay]);

  return debouncedValue;
}
```

```typescript
// app/hooks/use-local-storage.ts

import { useState, useEffect } from "react";

export function useLocalStorage<T>(
  key: string,
  initialValue: T,
): [T, (value: T) => void] {
  const [storedValue, setStoredValue] = useState<T>(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? (JSON.parse(item) as T) : initialValue;
    } catch {
      return initialValue;
    }
  });

  const setValue = (value: T) => {
    try {
      setStoredValue(value);
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
      console.error(`Error setting localStorage key "${key}":`, error);
    }
  };

  return [storedValue, setValue];
}
```

---

## 9. ROUTING

### 9.1 Configuração de Rotas

```typescript
// app/routes/__root.tsx

import { createRootRoute, Outlet } from '@tanstack/react-router';
import { MainLayout } from '@/ui/layouts/main-layout';

export const Route = createRootRoute({
    component: () => (
        <MainLayout>
            <Outlet />
        </MainLayout>
    ),
});
```

### 9.2 Lazy Loading (OBRIGATÓRIO para todas as páginas)

Toda nova página **deve** usar o padrão de dois arquivos para garantir code-splitting automático. O componente de página **nunca** deve ser importado diretamente no arquivo `.tsx` da rota.

**Arquivo `.tsx`** — contém apenas a definição da rota (metadados, `validateSearch`, `beforeLoad`):

```typescript
// app/routes/login.tsx

import { createFileRoute } from "@tanstack/react-router";

export const Route = createFileRoute("/login")({});
```

**Arquivo `.lazy.tsx`** — contém o componente, carregado sob demanda:

```typescript
// app/routes/login.lazy.tsx

import { createLazyFileRoute } from "@tanstack/react-router";
import { LoginPage } from "@pages/auth/login";

export const Route = createLazyFileRoute("/login")({
  component: LoginPage,
});
```

Quando a rota tem `validateSearch` ou `beforeLoad`, esses permanecem no `.tsx` (executam de forma eager, antes do chunk carregar):

```typescript
// app/routes/users.tsx

import { createFileRoute, redirect } from "@tanstack/react-router";

export const Route = createFileRoute("/users")({
  beforeLoad: ({ context }) => {
    if (!context.auth.isAuthenticated) {
      throw redirect({ to: "/login" });
    }
  },
  // ⚠️ NÃO adicionar component aqui — vai em users.lazy.tsx
});
```

```typescript
// app/routes/users.lazy.tsx

import { createLazyFileRoute } from "@tanstack/react-router";
import { UsersPage } from "@pages/users";

export const Route = createLazyFileRoute("/users")({
  component: UsersPage,
});
```

**O que NÃO fazer:**

```typescript
// ❌ ERRADO — importar o componente diretamente no .tsx
import { createFileRoute } from "@tanstack/react-router";
import { UsersPage } from "@pages/users"; // ← carrega eager, anula o code-split

export const Route = createFileRoute("/users")({
  component: UsersPage,
});
```

**Layouts e rotas sem componente** (ex: `__root.tsx`, `_authenticated.tsx`, rotas de redirect) são exceção — permanecem como arquivo único sem `.lazy.tsx`.

### 9.3 Configuração do Router

O `defaultPendingComponent` deve ser configurado no `createRouter` para exibir a `LoadingScreen` enquanto o chunk da página carrega:

```typescript
// main.tsx

import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { createRouter, RouterProvider } from '@tanstack/react-router';
import { routeTree } from './routeTree.gen';
import { LoadingScreen } from '@components/loading-screen';

const router = createRouter({
  routeTree,
  defaultPendingComponent: LoadingScreen,
  defaultPendingMs: 0,
});

declare module '@tanstack/react-router' {
    interface Register {
        router: typeof router;
    }
}

createRoot(document.getElementById('root')!).render(
    <StrictMode>
        <RouterProvider router={router} />
    </StrictMode>,
);
```

> **Nota**: O TanStack Router utiliza file-based routing. O arquivo `routeTree.gen.ts` é gerado automaticamente pelo plugin do Vite (`@tanstack/router-plugin/vite`). Cada arquivo em `app/routes/` corresponde a uma rota. Arquivos `.lazy.tsx` são detectados automaticamente pelo plugin e recebem code-splitting nativo. Guards de autenticação são implementados via `beforeLoad` nos arquivos `.tsx` (não `.lazy.tsx`).

---

## 10. PATH ALIASES

### 10.1 Configuração

```typescript
// vite.config.ts

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),

      // Layers
      "@app": path.resolve(__dirname, "./src/app"),
      "@ui": path.resolve(__dirname, "./src/ui"),

      // App layer
      "@hooks": path.resolve(__dirname, "./src/app/hooks"),
      "@services": path.resolve(__dirname, "./src/app/services"),
      "@entities": path.resolve(__dirname, "./src/app/entities"),
      "@routes": path.resolve(__dirname, "./src/app/routes"),
      "@lib": path.resolve(__dirname, "./src/app/lib"),

      // UI layer
      "@components": path.resolve(__dirname, "./src/ui/components"),
      "@pages": path.resolve(__dirname, "./src/ui/pages"),
      "@styles": path.resolve(__dirname, "./src/ui/styles"),
    },
  },
});
```

```json
// tsconfig.json
{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"],

      "@app/*": ["src/app/*"],
      "@ui/*": ["src/ui/*"],

      "@hooks/*": ["src/app/hooks/*"],
      "@services/*": ["src/app/services/*"],
      "@entities/*": ["src/app/entities/*"],
      "@routes/*": ["src/app/routes/*"],
      "@lib/*": ["src/app/lib/*"],

      "@components/*": ["src/ui/components/*"],
      "@pages/*": ["src/ui/pages/*"],
      "@styles/*": ["src/ui/styles/*"]
    }
  }
}
```

### 10.2 Uso

```typescript
// Uso correto de imports
import { Button } from "@components/button";
import { useUsers } from "@services/user/hooks/use-users";
import { User } from "@entities/user.entity";
import { cn } from "@lib/cn";
```

---

## 11. CHECKLIST PARA NOVAS FEATURES

### 11.1 Criando Novo Componente MVVM

- [ ] Criar pasta em `components/[feature-name]/`
- [ ] Criar `schema.ts` com validação Zod (Se necessário)
- [ ] Criar `model.ts` com hook de lógica (Se necessário)
- [ ] Criar `view.tsx` com UI pura
- [ ] Criar `index.tsx` conectando Model e View
- [ ] View recebe todas as props necessárias
- [ ] Nenhuma lógica na View (apenas renderização)
- [ ] Toda lógica no Model (hooks, mutations, form)
- [ ] **Todos os textos visíveis ao usuário usam `t()` do react-i18next** (sem strings hardcoded)
- [ ] Traduções adicionadas em `en`, `pt` e `es` nos arquivos de locale

### 11.2 Criando Novo Service

- [ ] Criar entity em `app/entities/` (Se não existir)
- [ ] Criar API client em `app/services/[entity]/` (Se não existir)
- [ ] Adicionar query keys em `app/services/user/hooks/query-keys.ts` (Se não existir)
- [ ] Criar React Query hooks em `app/services/[entity]/hooks` (Se não existir)
- [ ] Usar typed responses
- [ ] Tratar erros adequadamente
- [ ] Mensagens de erro expostas ao usuário traduzidas em `en`, `pt` e `es`

### 11.3 Criando Nova Página

- [ ] Criar página em `ui/pages/[page-name]/index.tsx`
- [ ] Usar React Query para data fetching (Se precisar)
- [ ] Componentes específicos em `components/`
- [ ] Loading e error states
- [ ] Adicionar **dois** arquivos de rota em `app/routes/`: `[rota].tsx` (definição + guards) e `[rota].lazy.tsx` (componente) — ver seção 9.2
- [ ] **Todos os textos visíveis ao usuário usam `t()` do react-i18next** (sem strings hardcoded)
- [ ] Traduções adicionadas em `en`, `pt` e `es` nos arquivos de locale

---

## 12. ANTI-PATTERNS (O QUE NÃO FAZER)

```typescript
// ❌ Fetch dentro de useEffect
useEffect(() => {
    fetch('/api/users').then(setUsers);
}, []);

// ✅ Usar React Query
const { data: users } = useUsers();

// ❌ Magic strings para cache
queryClient.invalidateQueries(['users']);

// ✅ Query keys centralizadas
queryClient.invalidateQueries({ queryKey: QUERY_KEYS.USERS.all });

// ❌ Lógica dentro do componente
const MyComponent = () => {
    const [data, setData] = useState();
    const handleSubmit = async () => { /* lógica */ };
    return <form>...</form>;
};

// ✅ Separar em Model/View/ViewModel
// model.ts → useMyComponentModel()
// view.tsx → MyComponentView (props apenas)
// index.tsx → conecta os dois

// ❌ Default exports
export default function Button() { }

// ✅ Named exports
export function Button() { };

// ❌ Usar `any`
const data: any = response.data;

// ✅ Tipar corretamente
const data: User[] = response.data;

// ❌ Constantes dentro do componente
const MyComponent = () => {
    const API_URL = '/api/users'; // ❌
    return <div>{API_URL}</div>;
};

// ✅ Constantes fora do componente
const API_URL = '/api/users';

const MyComponent = () => {
    return <div>{API_URL}</div>;
};
```

---

## 13. REFERÊNCIA RÁPIDA

### Imports Comuns

```typescript
// React Query
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";

// React Hook Form
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

// Zod
import { z } from "zod";

// Utils
import { cn } from "@/lib/utils";

// Entities
import { User } from "@/app/entities/user.entity";

// Services
import { useUsers, useCreateUser } from "@/app/services/user/hooks/use-users";

// Components
import { Button } from "@/ui/components/button/button";
```

### Convenções de Nomenclatura

| Tipo      | Padrão                | Exemplo                         |
| --------- | --------------------- | ------------------------------- |
| Component | `PascalCase`          | `UserCard`, `LoginForm`         |
| Hook      | `use[Name]`           | `useUsers`, `useLoginFormModel` |
| API       | `[entity]Api`         | `userApi`, `authApi`            |
| Query Key | `QUERY_KEYS.[ENTITY]` | `QUERY_KEYS.USERS.all`          |
| Schema    | `[name]Schema`        | `loginFormSchema`               |
| Type      | `[Name]`              | `User`, `LoginFormData`         |
| Page      | `[Name]Page`          | `UsersPage`, `LoginPage`        |
| View      | `[Name]View`          | `LoginFormView`                 |
| Model     | `use[Name]Model`      | `useLoginFormModel`             |

---

## 14. INTERNACIONALIZAÇÃO (i18n)

> **OBRIGATÓRIO**: Todo texto visível ao usuário DEVE ser internacionalizado. Nunca usar strings hardcoded na UI. Todos os idiomas abaixo são mandatórios.

### 14.1 Idiomas Suportados

| Código | Idioma    | Obrigatório |
| ------ | --------- | ----------- |
| `en`   | Inglês    | ✅ Sim      |
| `pt`   | Português | ✅ Sim      |
| `es`   | Espanhol  | ✅ Sim      |

### 14.2 Estrutura de Arquivos de Locale

```
frontend/src/
└── app/
    └── i18n/
        ├── index.ts              # Configuração do i18next
        ├── locales/
        │   ├── en/
        │   │   ├── common.json   # Textos globais (botões, erros genéricos, etc.)
        │   │   └── [feature].json # Textos específicos de cada feature
        │   ├── pt/
        │   │   ├── common.json
        │   │   └── [feature].json
        │   └── es/
        │       ├── common.json
        │       └── [feature].json
        └── types.d.ts            # Tipagem dos namespaces (optional but recommended)
```

### 14.3 Configuração do i18next

```typescript
// app/i18n/index.ts

import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import LanguageDetector from "i18next-browser-languagedetector";

import enCommon from "./locales/en/common.json";
import ptCommon from "./locales/pt/common.json";
import esCommon from "./locales/es/common.json";

export const defaultNS = "common";

export const resources = {
  en: { common: enCommon },
  pt: { common: ptCommon },
  es: { common: esCommon },
} as const;

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources,
    defaultNS,
    fallbackLng: "en",
    interpolation: {
      escapeValue: false, // React já faz escape por padrão
    },
  });

export default i18n;
```

### 14.4 Estrutura dos Arquivos de Tradução

Cada namespace de feature deve espelhar a mesma estrutura em todos os idiomas:

```jsonc
// locales/en/common.json
{
  "actions": {
    "save": "Save",
    "cancel": "Cancel",
    "delete": "Delete",
    "confirm": "Confirm",
  },
  "errors": {
    "required": "This field is required",
    "generic": "An unexpected error occurred. Please try again.",
  },
}
```

```jsonc
// locales/pt/common.json
{
  "actions": {
    "save": "Salvar",
    "cancel": "Cancelar",
    "delete": "Excluir",
    "confirm": "Confirmar",
  },
  "errors": {
    "required": "Este campo é obrigatório",
    "generic": "Ocorreu um erro inesperado. Tente novamente.",
  },
}
```

```jsonc
// locales/es/common.json
{
  "actions": {
    "save": "Guardar",
    "cancel": "Cancelar",
    "delete": "Eliminar",
    "confirm": "Confirmar",
  },
  "errors": {
    "required": "Este campo es obligatorio",
    "generic": "Ocurrió un error inesperado. Por favor intente de nuevo.",
  },
}
```

### 14.5 Uso nos Componentes

```typescript
// ❌ NUNCA hardcodar strings visíveis ao usuário
export function LoginFormView() {
  return (
    <form>
      <Button>Login</Button>           {/* ❌ */}
      <span>Email é obrigatório</span> {/* ❌ */}
    </form>
  );
}

// ✅ SEMPRE usar o hook useTranslation
import { useTranslation } from "react-i18next";

export function LoginFormView() {
  const { t } = useTranslation("common");

  return (
    <form>
      <Button>{t("actions.save")}</Button>          {/* ✅ */}
      <span>{t("errors.required")}</span>           {/* ✅ */}
    </form>
  );
}
```

### 14.6 Uso em Schemas Zod (Mensagens de Validação)

Mensagens de validação do Zod também devem ser traduzidas. A estratégia recomendada é centralizar as mensagens nos arquivos de locale e referenciá-las via `t()` no model:

```typescript
// components/login-form/model.ts
import { useTranslation } from "react-i18next";
import { z } from "zod";

export function useLoginFormModel() {
  const { t } = useTranslation("auth");

  const schema = z.object({
    email: z
      .string()
      .min(1, t("validation.emailRequired"))
      .email(t("validation.emailInvalid")),
    password: z
      .string()
      .min(1, t("validation.passwordRequired"))
      .min(6, t("validation.passwordMinLength")),
  });

  // ... resto do model
}
```

### 14.7 Regras Obrigatórias de i18n

| Regra                         | Descrição                                                                |
| ----------------------------- | ------------------------------------------------------------------------ |
| **Sem strings hardcoded**     | Nenhum texto visível ao usuário pode ser uma string literal no código.   |
| **Três idiomas obrigatórios** | Todo texto deve ter tradução em `en`, `pt` e `es`.                       |
| **Namespace por feature**     | Criar um namespace/arquivo de tradução separado por domínio de feature.  |
| **Fallback para inglês**      | O idioma de fallback é sempre o inglês (`en`).                           |
| **Detecção automática**       | Usar `i18next-browser-languagedetector` para detectar idioma do browser. |
| **Chaves descritivas**        | Usar chaves hierárquicas e descritivas (ex: `validation.emailRequired`). |

---

## 15. BACKEND — PADRÃO LAMBDA (NOVA ARQUITETURA — Python puro, zero FastAPI)

> **Cold start alvo: < 1s.** FastAPI + Mangum geravam cold starts de 15s+.
> A nova arquitetura usa Python puro com DI customizado. Migração 100% concluída (`refactor-052`,
> setembro/2026) — `backend/functions/` e `backend/shared/` foram removidos; `fastapi`/`mangum`
> fora do `requirements.txt`. Todo o backend vive em `backend/src/`.

### 15.1 Estrutura de Diretórios (nova arquitetura)

```
backend/
├── src/                              ← NOVA ARQUITETURA
│   ├── application/
│   │   ├── contracts/                # Controller base, Repository base
│   │   ├── controllers/<dominio>/    # HTTP handlers + schemas Pydantic
│   │   │   └── schemas/              # Body, Params, Query schemas
│   │   ├── entities/                 # Entidades de domínio (puras, sem ORM)
│   │   ├── errors/                   # HttpError, ApplicationError, ErrorCode
│   │   └── usecases/<dominio>/       # Lógica de negócio
│   ├── infra/
│   │   ├── clients/                  # Singletons de clientes externos (Cognito, etc.)
│   │   ├── database/                 # SQLAlchemy sync: session, models, mappers, repos, uow
│   │   ├── gateways/                 # Wrappers de serviços externos (AuthGateway, etc.)
│   │   └── services/                 # Serviços de infra reutilizáveis (ex: OrganizationBootstrap)
│   ├── kernel/di/                    # Registry DI + @injectable
│   ├── main/
│   │   ├── adapters/                 # lambda_http_adapter (event ↔ Controller)
│   │   ├── functions/<dominio>/      # Entry points Lambda (um arquivo por endpoint)
│   │   └── utils/                   # lambda_body_parser, lambda_error_response, cookies
│   └── shared/config/               # AppConfig (@injectable) + env.py
```

`backend/functions/` e `backend/shared/` (legacy FastAPI+Mangum) não existem mais — removidos na
Fase 7 do `refactor-052`.

### 15.2 Fluxo de um Request (nova arquitetura)

```
API Gateway → Lambda entry point (src/main/functions/<dominio>/<endpoint>.py)
    ↓
lambda_http_adapter(controller)
    ↓  parse body/params/query, extrai account_id do JWT authorizer, extrai cookies
Controller.execute(request)
    ↓  valida schemas Pydantic, checa requires_auth
Controller.handle(body, params, query, account_id, cookies)
    ↓
UseCase.execute(input)
    ↓  lógica de negócio; chama Gateway e/ou Repository
Gateway / Repository
    ↓  Cognito boto3 / SQLAlchemy Session
Response(status_code, body, cookies?)
    ↓
lambda_http_adapter → {"statusCode": ..., "body": ..., "cookies": [...]}
```

### 15.3 Como criar um novo endpoint

1. **Schema** → `src/application/controllers/<dominio>/schemas/<nome>_schema.py`
2. **UseCase** → `src/application/usecases/<dominio>/<nome>_usecase.py` com `@injectable`
3. **Controller** → `src/application/controllers/<dominio>/<nome>_controller.py` com `@injectable`
4. **Entry point** → `src/main/functions/<dominio>/<nome>.py` (copie um existente)
5. **Serverless** → adicione/atualize a função em `sls/functions/<dominio>.yml`

### 15.4 Entry point (exemplo: POST /auth/login)

```python
# src/main/functions/auth/login.py

# 1. Side-effect imports registram @injectable no Registry
import src.shared.config.app_config          # noqa: F401
import src.infra.gateways.auth_gateway        # noqa: F401
import src.application.usecases.auth.login_usecase    # noqa: F401
import src.application.controllers.auth.login_controller  # noqa: F401

from src.infra.database.session import init_session_factory
from src.shared.config.env import DATABASE_URL
from src.application.controllers.auth.login_controller import LoginController
from src.kernel.di.registry import Registry
from src.main.adapters.lambda_http_adapter import lambda_http_adapter

# 2. Inicializa pool Postgres (lazy, uma vez por container)
init_session_factory(DATABASE_URL)

# 3. Resolve DI — constrói toda a árvore de dependências (cold start)
_controller = Registry.get_instance().resolve(LoginController)

# 4. Handler exportado para o Lambda Runtime (warm start reusa este objeto)
handler = lambda_http_adapter(_controller)
```

### 15.5 Controller (exemplo)

```python
# src/application/controllers/auth/login_controller.py

@injectable
class LoginController(Controller):
    requires_auth = False          # True para rotas privadas
    body_schema = LoginBody        # Pydantic — validado automaticamente

    def __init__(self, login_usecase: LoginUseCase, config: AppConfig) -> None:
        self.login_usecase = login_usecase
        self.config = config

    async def handle(self, body: LoginBody, params, query, account_id, _cookies=None) -> Response:
        result = await self.login_usecase.execute(LoginInput(...))
        return Response(
            status_code=200,
            body={"sub": result.sub, "email": result.email},
            cookies=build_auth_cookies(result.id_token, result.refresh_token),
        )
```

Respostas fora do JSON padrão (`Response`, `src/application/contracts/controller.py`):

```python
Response.redirect("https://app/...?connected=instagram", cookies=[...])   # 302 + Location
Response(status_code=200, raw_body=markdown, headers={"Content-Type": "text/markdown",
         "Content-Disposition": "attachment; filename=post.md"})           # arquivo/texto
Response(status_code=200, raw_body=b64, is_base64=True)                    # binário
```

Entrada: `self.request.raw_body` (corpo original, já decodificado de base64) e `self.request.headers`
(lower-case) — p/ webhooks com assinatura (Stripe). Corpo não-JSON não gera 400: chega como
`body={}` + `raw_body`.

Lambdas não-HTTP: `WorkerHandler` + `lambda_worker_adapter` (invoke assíncrono/cron, sem retorno)
e `FunctionHandler` + `lambda_function_adapter` (invoke síncrono com retorno, ex.: `image_adapter`).
Despacho entre Lambdas só via `src/infra/gateways/jobs/` (`WorkerDispatcherPort.dispatch(WorkerKey, payload)`,
`FunctionInvokerPort.invoke_sync(FunctionKey, payload)`) — nunca `boto3.client("lambda")` fora do gateway.

### 15.6 Regras do Backend (nova arquitetura)

| Regra | Descrição |
| --- | --- |
| **Uma Lambda por endpoint** | `src/main/functions/<dominio>/<endpoint>.py` — um arquivo por Lambda. **Exceção sancionada (limite de 500 recursos CloudFormation):** endpoints HTTP são agrupados em **uma Lambda por domínio** via `lambda_router_adapter(ROUTES, fallback=Mangum(app))` em `functions/<dominio>_api/handler.py` — rotas Clean Arch casam primeiro, o restante cai no app FastAPI legacy do domínio. Novo endpoint = novo `Route` na tabela do domínio + novo `httpApi` event no YAML existente; **nunca** uma função nova no `serverless.yml`. Quando o domínio ficar 100% Clean Arch, o entrypoint move para `src/main/functions/<dominio>/api.py` sem `fallback`. |
| **Zero FastAPI/Mangum** | Novos endpoints NUNCA usam FastAPI ou Mangum |
| **DI via @injectable** | Toda classe de infra/usecase/controller usa `@injectable` |
| **Side-effect imports** | Entry point importa todos os módulos com `@injectable` antes de `Registry.resolve()` |
| **Session como factory** | `init_session_factory()` registra `Session` como factory (nova por request) |
| **Controller async** | `handle()` sempre assíncrono; o adapter usa `asyncio.run()` |
| **Cookies via `Response.cookies`** | Cookies httpOnly usam campo `cookies: list[str]` no `Response` |
| **Desacoplamento de vendors** | Toda integração externa fica em `src/infra/gateways/` — ver §21 |
| **Type hints obrigatórios** | Todas as funções devem ter type hints completos |
| **Pydantic v2 para I/O** | Schemas declarados no controller como `body_schema`, `params_schema`, `query_schema` |

### 15.7 Hierarquia de erros

```
Exception
├── HttpError          (status_code, code, message) → BadRequest, Unauthorized
├── ApplicationError   (code, status_code, message) → ResourceNotFound, EmailAlreadyInUse
└── pydantic.ValidationError                         → capturado pelo adapter → 400 VALIDATION
```

O `lambda_http_adapter` trata na ordem:
1. `ValidationError` → 400 VALIDATION com lista `[{field, error}]`
2. `ClientError` boto3/Cognito → mapeado por `map_cognito_error`
3. `HttpError` → status_code/code/message direto
4. `ApplicationError` → idem
5. Qualquer outra → 500 INTERNAL_SERVER_ERROR

### 15.8 Migração legacy (FastAPI) — concluída

A migração incremental de `backend/functions/`+`backend/shared/` (FastAPI+Mangum) para
`backend/src/` (`refactor-052`) terminou em setembro/2026: os dois diretórios legacy foram
apagados e `fastapi`/`mangum` saíram do `requirements.txt`. Todo o backend — HTTP e workers
assíncronos/agendados — vive em `backend/src/`. Toda Lambda usa obrigatoriamente esse padrão
(clean arch: controllers → usecases → gateways).

Nota histórica: `backend/shared/db/models/user.py` (modelo legacy) foi substituído por
`backend/src/infra/database/models/legacy/user.py` — use este (ou os `_model.py` mais recentes)
em qualquer código novo.

---

## 15. PostgreSQL

### 15.1 Conceito

O sistema usa **PostgreSQL via Neon Serverless** com suporte para embeddings via **pgvector**. Cada entidade possui sua própria tabela relacional com estrutura normalizada. Neon oferece:

- Connection pooling automático
- Escalabilidade serverless (sem gerenciamento de infraestrutura)
- Compatibilidade total com PostgreSQL 15+
- Integração com pgvector para busca semântica (embeddings)

| Recurso      | Tipo       | Descrição                         |
| ------------ | ---------- | --------------------------------- |
| **Banco**    | PostgreSQL | Neon Serverless                   |
| **ORM**      | SQLAlchemy | Async SQLAlchemy 2.0+             |
| **Extensão** | pgvector   | Busca semântica com embeddings    |
| **Conexão**  | psycopg    | Adaptador async (psycopg[binary]) |

### 15.2 Migrations (Alembic)

O projeto usa **Alembic** para versionamento do schema. Os arquivos ficam em `backend/alembic/versions/`.

**Comandos — executar dentro de `backend/`:**

```bash
# Aplicar todas as migrations pendentes
python -m alembic upgrade head

# Ver estado atual (qual revision está aplicada)
python -m alembic current

# Criar nova migration (autogenerate detecta diff dos models)
python -m alembic revision --autogenerate -m "descricao da mudanca"

# Reverter tudo
python -m alembic downgrade base
```

> A `DATABASE_URL` deve estar configurada no ambiente (`.env` ou variável de sistema) antes de rodar qualquer comando.

---

### 15.3 Schema Relacional - Estrutura de Tabelas

```sql
-- Exemplo: Usuários com busca semântica
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Exemplo: Embeddings para conteúdo com busca semântica
CREATE TABLE content (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    embedding vector(1536),  -- pgvector para embeddings de 1536 dimensões
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Índice para busca semântica rápida
CREATE INDEX ON content USING ivfflat (embedding vector_cosine_ops);
```

### 15.3 PostgreSQL Client Compartilhado

```python
# backend/shared/db/client.py

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.environ["DATABASE_URL"]

# Criar engine async (compatible com Neon)
engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,  # Verifica conexões antes de usar
)

# Session factory para ser injetada nas funções
AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    async_create_engine=True,
)

async def get_db():
    """Dependency injection para obter sessão do banco"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
```

```python
# backend/shared/db/models.py

from sqlalchemy import Column, String, DateTime, func, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from pgvector.sqlalchemy import Vector
import uuid
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
    full_name = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Content(Base):
    __tablename__ = "content"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    embedding = Column(Vector(1536))  # pgvector para busca semântica
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
```

### 15.4 Enums no Banco de Dados

**Regra**: Enums são armazenados como `String` no banco de dados. O tratamento como enum ocorre **somente no código** (Python e TypeScript), nunca como tipo `ENUM` nativo do PostgreSQL.

**Motivação:**

- Evita migrações destrutivas ao adicionar/remover valores (alterar um `ENUM` nativo no PostgreSQL requer `ALTER TYPE`, que pode ser bloqueante)
- Simplifica o rollback de deploys (um novo valor de string nunca quebra versões anteriores da aplicação)
- Reduz acoplamento entre o schema do banco e o código da aplicação

**Backend (Python):**

```python
# Correto — coluna definida como String no banco
import enum
from sqlalchemy import Column, String

class PipelineStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"

class Pipeline(Base):
    __tablename__ = "pipelines"

    # String no banco; enum apenas no código
    status = Column(String(50), nullable=False, default=PipelineStatus.DRAFT)
```

```python
# Correto — Pydantic valida o enum na camada de I/O
from pydantic import BaseModel

class PipelineResponse(BaseModel):
    status: PipelineStatus  # Pydantic converte string → enum automaticamente
```

**Frontend (TypeScript):**

```typescript
// Correto — enum apenas no código, recebe string da API
export enum PipelineStatus {
  Draft = "draft",
  Active = "active",
  Paused = "paused",
}
```

| Prática               | Correto                       | Incorreto                      |
| --------------------- | ----------------------------- | ------------------------------ |
| Tipo da coluna no ORM | `Column(String(50))`          | `Column(Enum(PipelineStatus))` |
| Tipo no banco (SQL)   | `VARCHAR`                     | `ENUM` nativo do PostgreSQL    |
| Validação na entrada  | Pydantic com `str, enum.Enum` | Constraint direto no banco     |

---

## 16. CI/CD — GITHUB ACTIONS

### 16.1 Visão Geral do Pipeline

O repositório possui dois workflows independentes, um para cada pacote. Ambos seguem o mesmo fluxo:

```
Push/PR → Testes → Build → Deploy
```

### 16.2 Estrutura dos Workflows

```yaml
# .github/workflows/backend.yml  (simplificado)
name: Backend CI/CD

on:
  push:
    branches: [main]
    paths: ["backend/**"]
  pull_request:
    paths: ["backend/**"]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -r backend/requirements-dev.txt
      - run: pytest backend/ --tb=short

  deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Deploy Lambdas
        run: # script de deploy (ex: AWS CLI / Serverless Framework / SAM)
```

```yaml
# .github/workflows/frontend.yml  (simplificado)
name: Frontend CI/CD

on:
  push:
    branches: [main]
    paths: ["frontend/**"]
  pull_request:
    paths: ["frontend/**"]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: "20" }
      - run: npm ci --prefix frontend
      - run: npm run test --prefix frontend

  build-and-deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: "20" }
      - run: npm ci --prefix frontend
      - run: npm run build --prefix frontend
      - name: Upload to S3
        run: aws s3 sync frontend/dist s3://${{ secrets.S3_BUCKET }} --delete
      - name: Invalidate CloudFront
        run: aws cloudfront create-invalidation --distribution-id ${{ secrets.CF_DISTRIBUTION_ID }} --paths "/*"
```

### 16.3 Sobre o Monorepo e Pipelines Separados

O projeto usa **um único repositório (monorepo)** com dois workflows independentes que são acionados pelo `paths` filter do GitHub Actions. Isso é viável e recomendado:

- O workflow de **backend** só é acionado se arquivos em `backend/**` foram alterados.
- O workflow de **frontend** só é acionado se arquivos em `frontend/**` foram alterados.
- PRs que alteram os dois pacotes disparam ambos os workflows em paralelo.

---

## 17. SERVERLESS FRAMEWORK — ESTRUTURA DE INFRAESTRUTURA

### 17.1 Estrutura de Diretórios

O arquivo `serverless.yml` na raiz do `backend/` é apenas o ponto de entrada — toda a configuração real fica modularizada em `sls/`:

```
backend/
├── serverless.yml          # Entrada principal (apenas referências a sls/)
└── sls/
    ├── config/
    │   ├── env.yml         # Variáveis de ambiente (referências a recursos AWS)
    │   └── role.yml        # IAM Role das Lambdas
    ├── functions/
    │   ├── auth.yml        # Funções de autenticação
    │   ├── accounts.yml    # Funções de conta
    │   └── <domínio>.yml   # Um arquivo por domínio
    └── resources/
        ├── UserPool.yml         # Cognito User Pool + Client
        ├── Database.yml         # Configurações de conexão com Neon PostgreSQL
        └── <recurso>.yml        # Um arquivo por recurso AWS
```

O ponto mais importante é a **separação por responsabilidade**: o `serverless.yml` raiz apenas faz `${file(...)}` para cada parte, mantendo o arquivo principal pequeno e cada recurso/função isolado e fácil de manter.

---

### 17.2 Provider

```yaml
provider:
  name: aws
  region: sa-east-1
  runtime: python3.12
  memorySize: 128
  stage: ${opt:stage, 'dev'}
  environment: ${file(./sls/config/env.yml)} # env por referências a recursos
  iam:
    role: ${file(./sls/config/role.yml)} # IAM centralizado
  httpApi:
    disableDefaultEndpoint: ${env:DISABLE_DEFAULT_APIGW_ENDPOINT, false}
    authorizers:
      CognitoAuthorizer: # JWT via Cognito
        type: jwt
        identitySource: $request.header.Authorization
        issuerUrl: !GetAtt UserPool.ProviderURL
        audience:
          - !Ref UserPoolClient

package:
  individually: true # Bundle separado por função
```

---

### 17.3 Funções — Padrões de Trigger

Cada função aponta para o handler da Lambda correspondente. Tipos de trigger suportados:

| Tipo            | Exemplo de uso                          |
| --------------- | --------------------------------------- |
| HTTP (API GW)   | `httpApi: method/path + authorizer`     |
| S3 Event        | `s3: bucket + event s3:ObjectCreated:*` |
| SQS             | `sqs: arn + batchSize`                  |
| Cognito Trigger | `cognitoUserPool: pool + trigger`       |

Funções com requisitos especiais (ex: processamento pesado) devem sobrescrever `memorySize` e `timeout` no próprio arquivo de função.

---

### 17.4 Recursos AWS Provisionados

| Recurso             | Serviço                   | Destaques                                                          |
| ------------------- | ------------------------- | ------------------------------------------------------------------ |
| `UserPool`          | Cognito                   | Email como username, PreTokenGeneration trigger, SES custom email  |
| `UserPoolClient`    | Cognito                   | `GenerateSecret: true`, AccessToken 12h, Refresh token com rotação |
| `Database`          | Neon PostgreSQL           | Serverless, pgvector integrado, connection pooling automático      |
| `APIGWCustomDomain` | API GW v2 + ACM + Route53 | Domínio customizado opcional via `Condition`                       |

Recursos opcionais (ex: S3, CloudFront, SQS) devem ser adicionados conforme necessidade da feature.

---

### 17.5 IAM Role (role.yml)

Centralizado em `sls/config/role.yml`. Padrão mínimo:

```yaml
# Secrets Manager - Para obter DATABASE_URL se armazenado como secret
- Effect: Allow
  Action: [secretsmanager:GetSecretValue]
  Resource: !Sub "arn:aws:secretsmanager:${AWS::Region}:${AWS::AccountId}:secret:neon/database-*"

# Cognito
- Effect: Allow
  Action: [cognito-idp:AdminDeleteUser]
  Resource: !GetAtt UserPool.Arn
```

**Nota**: A conexão com Neon PostgreSQL usa a `DATABASE_URL` como variável de ambiente. O Neon gerencia a autenticação via connection string. Adicionar permissões apenas para os recursos efetivamente utilizados (princípio do menor privilégio).

### 17.5.1 ⚠️ Lambda invocando Lambda (`client.invoke`) — checklist obrigatório

Sempre que uma Lambda invoca outra diretamente via `boto3.client("lambda").invoke(...)` (padrão usado pelos dispatchers assíncronos, ex: `shared/services/analysis_dispatcher.py`, `logo_describe_dispatcher.py`, `sqs_dispatcher.py`), **três coisas precisam ser adicionadas juntas** — esquecer qualquer uma delas faz a invocação falhar silenciosamente, porque esses dispatchers capturam a exceção e só logam (para não derrubar o handler que disparou o worker):

1. **Permissão IAM** — adicionar o ARN da função de destino em `sls/config/role.yml`, no bloco `lambda:InvokeFunction`:
   ```yaml
   - Fn::Sub: "arn:${AWS::Partition}:lambda:${AWS::Region}:${AWS::AccountId}:function:${self:service}-${self:provider.stage}-<nomeDoWorker>"
   ```
2. **ARN disponível como env var** na Lambda que faz o `invoke` — normalmente via `Fn::GetAtt: [<NomeCloudFormation>LambdaFunction, Arn]` no bloco `environment:` da função em `sls/functions/*.yml` (ex: `ANALYSIS_WORKER_ARN`, `LOGO_DESCRIBE_WORKER_ARN`).
3. **A função de destino declarada** em `sls/functions/*.yml`, com `handler`, `layers` e `package.patterns` corretos.

**Este bug já ocorreu mais de uma vez em produção**: o worker fica declarado e funcional, mas como o passo (1) foi esquecido, toda invocação falha com `AccessDeniedException (... not authorized to perform: lambda:InvokeFunction on resource: ...)`. Como o dispatcher só loga o erro, o restante do fluxo (ex: `save_step1`) responde normalmente ao usuário, e o sintoma observado é um campo de status (`analysis_status`, `logo_status` etc.) preso para sempre em `pending`/`processing` — sem nenhum erro visível na tela e sem nenhum log no worker de destino (porque ele nunca chegou a rodar).

**Como diagnosticar esse sintoma no futuro**: se um status assíncrono nunca sai de `pending`, primeiro checar os logs da Lambda que **dispara** o worker (não do worker em si) por `AccessDeniedException` / `lambda:InvokeFunction`. Se o worker de destino tem zero log streams (`aws logs describe-log-streams`), ele nunca foi invocado — é quase sempre permissão IAM faltando, não bug de lógica no worker.

**Checklist ao criar um novo worker assíncrono invocado por outra Lambda:**
- [ ] Worker declarado em `sls/functions/*.yml`
- [ ] ARN do worker exposto como env var na(s) Lambda(s) que o invocam (`Fn::GetAtt`)
- [ ] ARN do worker adicionado ao bloco `lambda:InvokeFunction` de `sls/config/role.yml`
- [ ] Testado em ambiente real (não só localmente) — permissão IAM não aparece em testes unitários nem no `sls package`, só falha em runtime

### 17.5.2 Tradeoff de Regiões: Neon (Ohio) × AWS (São Paulo)

| Serviço                      | Região                  |
| ---------------------------- | ----------------------- |
| Neon PostgreSQL              | `us-east-2` (Ohio)      |
| Lambda, API Gateway, Cognito | `sa-east-1` (São Paulo) |

Os dois ficam em regiões diferentes de propósito. A base de usuários do MVP é brasileira, então Cognito + Lambda + API Gateway em `sa-east-1` minimiza a latência de autenticação e requests HTTP. O Neon ficou em Ohio porque foi onde o projeto foi criado inicialmente, e como ele conecta via hostname (o `DATABASE_URL` carrega a região no próprio endpoint), não há acoplamento com a região AWS do deploy.

**Consequência:** cada query Postgres a partir de um Lambda paga ~150ms de round-trip cross-region. Aceitável enquanto o MVP tem poucas queries por request.

**Revisar se:**

- O volume de queries por request crescer (ex: listagens com N+1 ou agregações em tempo real).
- A base de usuários expandir para fora do Brasil.
- O custo de transferência cross-region se tornar relevante.

**Como mudar no futuro:** recriar o projeto Neon em `sa-east-1` (Neon suporta a região) e atualizar `DATABASE_URL` no `.env` e no Secrets Manager. Nenhuma mudança de código é necessária — só o hostname muda.

---

### 17.6 Variáveis de Ambiente (env.yml)

Todas as variáveis devem ser referências dinâmicas a recursos AWS (`!Ref`, `!GetAtt`, `!If`). Evitar hardcode de ARNs ou nomes de recursos.

```yaml
# sls/config/env.yml
COGNITO_CLIENT_ID: !Ref UserPoolClient
COGNITO_POOL_ID: !Ref UserPool
MAIN_TABLE_NAME: !Ref MainTable
```

Variáveis externas (ex: chaves de API de terceiros) devem vir de `${env:VARIAVEL}` ou AWS Secrets Manager.

---

## 18. AUTENTICAÇÃO E SEGURANÇA

### 18.1 Estratégia de Autenticação

- **Provider**: AWS Cognito (User Pool)
- **Métodos**: email/senha (nativo) + Google OAuth (federado via Cognito Identity Provider)
- **Fluxo**: Frontend autentica com Cognito via Amplify → Cognito retorna ID Token (JWT) → Backend valida o token com JWKS do Cognito
- **Token storage**: gerenciado pelo `@aws-amplify/auth` (internamente em `localStorage`)

### 18.2 Dependências de Auth (Backend)

| Biblioteca                  | Uso                                                   |
| --------------------------- | ----------------------------------------------------- |
| `python-jose[cryptography]` | Validação de JWT com JWKS endpoint do Cognito (RS256) |

### 18.3 Política de Tokens

- **Algoritmo**: RS256 (assinado pelo Cognito, verificado via JWKS público)
- **JWKS endpoint**: `https://cognito-idp.{region}.amazonaws.com/{userPoolId}/.well-known/jwks.json`
- **Token usado no Backend**: ID Token (contém `sub`, `email`, `cognito:username`)
- **Refresh**: gerenciado automaticamente pelo `@aws-amplify/auth` no Frontend
- **Variáveis de ambiente Backend**: `COGNITO_USER_POOL_ID`, `COGNITO_CLIENT_ID`, `COGNITO_REGION`

### 18.4 Validação de Token no Backend

```python
# shared/auth.py

import os
import httpx
from jose import jwt, JWTError
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

REGION = os.getenv("COGNITO_REGION")
USER_POOL_ID = os.getenv("COGNITO_USER_POOL_ID")
CLIENT_ID = os.getenv("COGNITO_CLIENT_ID")
JWKS_URL = f"https://cognito-idp.{REGION}.amazonaws.com/{USER_POOL_ID}/.well-known/jwks.json"


async def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)) -> dict:
    token = credentials.credentials
    try:
        async with httpx.AsyncClient() as client:
            jwks = (await client.get(JWKS_URL)).json()
        payload = jwt.decode(token, jwks, algorithms=["RS256"], audience=CLIENT_ID)
        return {"sub": payload["sub"], "email": payload.get("email")}
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado")
```

### 18.5 Segurança

- Senhas gerenciadas pelo Cognito (nunca trafegam para o Backend)
- Cognito Hosted UI utilizado para o fluxo Google OAuth (redirect)
- CORS configurado no FastAPI (origins permitidos via env var `ALLOWED_ORIGINS`)

### 18.6 CORS (Cross-Origin Resource Sharing)

Cada Lambda FastAPI deve incluir `CORSMiddleware`:

```python
from fastapi.middleware.cors import CORSMiddleware
import os

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 18.7 Rotas Protegidas (Frontend)

- Guard via TanStack Router `beforeLoad`: verifica sessão ativa com `fetchAuthSession()` do Amplify
- Se não autenticado, redireciona para `/login` via `throw redirect({ to: '/login' })`
- Axios request interceptor: obtém o ID Token atualizado via `fetchAuthSession()` e injeta no header `Authorization: Bearer {idToken}`
- Axios response interceptor: em 401, chama `signOut()` e redireciona para `/login`

---

## 19. DEPENDÊNCIAS DO PROJETO

### 19.1 Backend (requirements.txt)

| Pacote                      | Versão mín. | Uso                               |
| --------------------------- | ----------- | --------------------------------- |
| `fastapi`                   | >=0.115.0   | Framework HTTP                    |
| `mangum`                    | >=0.19.0    | Adapter Lambda↔ASGI               |
| `pydantic`                  | >=2.10.0    | Validação request/response        |
| `sqlalchemy`                | >=2.0.0     | ORM async para PostgreSQL         |
| `psycopg[binary]`           | >=3.1.0     | Adaptador PostgreSQL async        |
| `pgvector`                  | >=0.2.0     | Suporte pgvector para SQLAlchemy  |
| `python-jose[cryptography]` | >=3.3.0     | Validação JWT com JWKS do Cognito |
| `python-dotenv`             | >=1.0.0     | Env vars em dev                   |

### 19.2 Backend Dev (requirements-dev.txt)

| Pacote           | Versão mín. | Uso                              |
| ---------------- | ----------- | -------------------------------- |
| `pytest`         | >=8.3.0     | Test runner                      |
| `pytest-asyncio` | >=0.24.0    | Suporte async nos testes         |
| `pytest-mock`    | >=3.14.0    | Mock fixtures                    |
| `pytest-cov`     | >=5.0.0     | Coverage para testes             |
| `testcontainers` | >=3.7.0     | PostgreSQL container para testes |
| `httpx`          | >=0.27.0    | TestClient async (FastAPI)       |
| `ruff`           | >=0.8.0     | Linting + formatação Python      |

### 19.3 Frontend Runtime (package.json — dependencies)

| Pacote                      | Uso                           |
| --------------------------- | ----------------------------- |
| `react` / `react-dom` @19   | Framework UI                  |
| `@tanstack/react-router` @1 | Roteamento SPA (file-based)   |
| `@tanstack/react-query` @5  | Server state management       |
| `@aws-amplify/auth` @6      | Autenticação Cognito + Google |
| `axios` @1                  | HTTP client                   |
| `react-hook-form` @7        | Formulários                   |
| `@hookform/resolvers` @3    | Integração RHF + Zod          |
| `zod` @3                    | Validação de schemas          |
| `clsx` + `tailwind-merge`   | Class name utilities          |
| `class-variance-authority`  | Component variants (CVA)      |
| `@iconify/react`            | Ícones (Solar icon set)       |

### 19.4 Frontend Dev (package.json — devDependencies)

| Pacote                                               | Uso                       |
| ---------------------------------------------------- | ------------------------- |
| `vite` @6 + `@vitejs/plugin-react`                   | Build tool                |
| `typescript` @5                                      | Type system               |
| `tailwindcss` @4 + `@tailwindcss/vite`               | CSS utility framework     |
| `vitest`                                             | Test runner               |
| `@testing-library/react` + `jest-dom` + `user-event` | Test utilities            |
| `jsdom`                                              | DOM environment p/ testes |
| `msw`                                                | Mock Service Worker       |

---

## 20. QUALIDADE DE CÓDIGO

### 20.1 Ferramentas por Pacote

| Ferramenta       | Escopo        | Propósito                                              |
| ---------------- | ------------- | ------------------------------------------------------ |
| **ESLint**       | Frontend      | Linting de TypeScript/React                            |
| **Prettier**     | Frontend      | Formatação de código (estilo AirBnb)                   |
| **Ruff**         | Backend       | Linting e formatação Python (substitui flake8 + black) |
| **EditorConfig** | Compartilhado | Consistência de indentação e encoding entre editores   |

### 20.2 EditorConfig (Raiz do Repositório)

```ini
# .editorconfig
root = true

[*]
indent_style = space
indent_size = 4
end_of_line = lf
charset = utf-8
trim_trailing_whitespace = true
insert_final_newline = true

[*.{ts,tsx,js,jsx,json,yaml,yml,md}]
indent_size = 2
```

### 20.3 Padrão de importações

**NUNCA** deixe os imports de libs junto dos imports de arquivos do projeto, e os imports de libs sempre vem primeiro, exemplo:

Certo:

```ts
import { useQuery } from "@tanstack/react-query";

import { contentService } from "@services/content";
import { CONTENT_QUERY_KEYS } from "./query-keys";
import { TERMINAL_STATUSES } from "../types";
```

Errado:

```ts
import { contentService } from "@services/content";
import { useQuery } from "@tanstack/react-query";
import { CONTENT_QUERY_KEYS } from "./query-keys";
import { TERMINAL_STATUSES } from "../types";
```

Certo:

```py
from __future__ import annotations

import json
import logging
import re
import uuid

from shared.ai import AIProvider, get_ai_provider
from shared.ai.prompts import CONTENT_GENERATION_SYSTEM, build_content_prompt
from shared.db.models.content import Content, ContentStatus
from shared.db.models.organization import OnboardingProfile, Workspace
from shared.db.session import get_session
```

Errado:

```py
from shared.ai.prompts import CONTENT_GENERATION_SYSTEM, build_content_prompt
import json
import logging
from __future__ import annotations
from shared.ai import AIProvider, get_ai_provider
import re
from shared.db.models.organization import OnboardingProfile, Workspace
import uuid
from shared.db.models.content import Content, ContentStatus
from shared.db.session import get_session
```

---

## 21. POLÍTICA DE DESACOPLAMENTO DE INTEGRAÇÕES EXTERNAS

> **Objetivo**: garantir retrofit rápido de qualquer fornecedor externo sem alterar schema, services ou UI.

### 21.1 Regra geral

Toda integração externa (pagamento, LLM, embeddings, storage, auth, social, e-mail, analytics) **DEVE** ser acessada via:

1. **Interface ABC** em `backend/src/infra/gateways/<domínio>/base.py` (ex.: `PaymentProvider`, `EmbeddingProvider`, `AIProvider`)
2. **Adapter isolado** em `backend/src/infra/gateways/<domínio>/<vendor>_provider.py` (ex.: `stripe_provider.py`, `openai_embedding_provider.py`)
3. **Factory** em `backend/src/infra/gateways/<domínio>/factory.py` seleciona o provider via env var

### 21.2 Proibições (non-negotiable)

| Proibido | Correto |
|---|---|
| `import stripe` em services ou handlers | `import stripe` **somente** em `src/infra/gateways/payments/stripe_provider.py` |
| `import openai` para embeddings fora do adapter | `import openai` **somente** em `src/infra/gateways/ai/openai_embedding_provider.py` |
| Colunas `stripe_customer_id`, `openai_*` no banco | `payment_provider + external_customer_id + provider_metadata JSONB` |
| Rotas/Lambdas com nome de vendor (`billing_stripe_webhook`) | Nomes neutros (`billing_payment_webhook`) |
| SDK de vendor no frontend | Tudo via API backend |

### 21.3 Env vars de seleção de provider

| Domínio | Env var | Valores válidos |
|---|---|---|
| Pagamento | `PAYMENT_PROVIDER` | `stripe` |
| LLM texto | `LLM_TEXT_PROVIDER` | `openai`, `anthropic` |
| Embeddings | `EMBEDDING_PROVIDER` | `openai` |
| Imagem | `IMAGE_PROVIDER` | `gpt`, `grok`, `gemini` |

### 21.4 Schema polimórfico para integrações

```python
# Correto — agnóstico de provider
class Subscription(Base):
    payment_provider: str          # "stripe" | "mercadopago"
    external_customer_id: str      # ID no sistema do provider
    external_subscription_id: str  # ID único no sistema do provider
    # provider_metadata: JSONB     # dados opcionais específicos do provider

# Errado
class Subscription(Base):
    stripe_customer_id: str        # acopla ao Stripe
```

### 21.5 Padrão de novo adapter

Para adicionar um novo provider (ex.: MercadoPago):
1. Implementar `MercadoPagoPaymentProvider(PaymentProvider)` em `shared/payments/mercadopago_provider.py`
2. Registrar no `shared/payments/factory.py`
3. Setar `PAYMENT_PROVIDER=mercadopago` no ambiente
4. Criar migration Alembic **somente se** o schema precisar de campos novos (normalmente não precisa)
5. Zero mudanças em services, rotas ou frontend

### 21.6 Checklist de PR

Antes de aprovar qualquer PR com integração externa:
- [ ] `grep -r "import <sdk>"` confirma que SDK só aparece no adapter
- [ ] Nenhuma coluna nova com nome de vendor no schema
- [ ] Nenhuma rota/Lambda com nome de vendor
- [ ] Factory atualizada se novo provider foi adicionado
- [ ] Env var documentada em `env.yml`

---

## 22. Estratégia de Rollback

### 22.1 O que a pipeline faz (e não faz)

O CI/CD **nunca executa `alembic downgrade`**. O pipeline só avança (`upgrade head`). Isso significa que rollback de schema de banco é sempre manual.

| Camada | Revert de PR resolve? | Observação |
|---|---|---|
| **Lambda (backend)** | ✅ Sim | `serverless deploy` re-sobe todas as funções com o código do commit revertido |
| **Frontend (S3 + CloudFront)** | ✅ Sim | Rebuild + sync S3 + invalidação CloudFront automáticos |
| **Migrations Alembic (PostgreSQL)** | ❌ Não | CI só roda `upgrade head` — downgrade é manual |
| **DynamoDB** | ❌ Não via CI | PITR habilitado em prod para restauração pontual via console AWS |
| **Cognito / IAM / S3 buckets** | ⚠️ Parcialmente | CloudFormation atualiza recursos, mas dados (usuários cadastrados, etc.) não são revertidos |

### 22.2 Rollback de código (Lambda + frontend)

Basta reverter o PR pelo GitHub (botão "Revert"). Isso cria um novo commit de merge na branch, que dispara a pipeline normalmente e re-deploya o estado anterior do código.

**Fluxo**:
1. Abrir o PR no GitHub → clicar em "Revert"
2. Fazer merge do PR de revert
3. Pipeline roda: testes → migration validation → deploy
4. Lambda e frontend voltam ao estado anterior automaticamente

Para pular o deploy sem reverter (ex.: pausar um deploy problemático sem criar revert):
```
git commit -m "fix: ajuste pontual [skip deploy]"
```
Testes ainda rodam, mas o `serverless deploy` e o S3 sync são ignorados.

### 22.3 Rollback de banco (Alembic)

O CI nunca faz downgrade. Se uma migration criou um problema, o rollback é manual:

```bash
cd backend

# Ver estado atual e histórico
alembic current
alembic history --verbose

# Voltar uma migration
alembic downgrade -1

# Voltar para uma revision específica
alembic downgrade <revision_id>   # ex: alembic downgrade 0019
```

**Importante**: em prod, executar o downgrade antes de reverter o código no GitHub, para evitar que o código novo rode contra o schema antigo.

### 22.4 Quando NÃO fazer downgrade (caso mais comum)

Se a migration já foi aplicada em prod e há dados no schema novo, o downgrade pode ser destrutivo (drop de coluna = perda de dados). Nesses casos, o caminho correto é:

1. **Manter o schema atual** (não fazer downgrade)
2. **Reverter o código** via revert de PR (o novo código não usa as colunas novas)
3. **Criar uma nova migration de correção** no próximo PR, se necessário

### 22.5 Checklist de rollback de incidente

```
[ ] 1. Avaliar se migration foi aplicada em prod (alembic current no ambiente)
[ ] 2. Se migration OK para reverter: executar alembic downgrade <rev> manualmente
[ ] 3. Reverter o PR no GitHub
[ ] 4. Aguardar pipeline completar (testes + deploy)
[ ] 5. Verificar logs no CloudWatch (grupo: /aws/lambda/auropost-<stage>-<function>)
[ ] 6. Validar frontend em produção
[ ] 7. Se DynamoDB afetado: restaurar via PITR no console AWS (prod only)
```

---

**Última atualização**: Maio 2026
**Versão**: 2.1.0
