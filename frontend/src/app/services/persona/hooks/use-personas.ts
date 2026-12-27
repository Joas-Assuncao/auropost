import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  listPersonas,
  createPersona,
  updatePersona,
  deletePersona,
  advanceStep3,
  type ICreatePersonaInput,
  type IUpdatePersonaInput,
} from "../index";

const PERSONA_KEYS = {
  all: ["onboarding", "step3", "personas"] as const,
};

export function usePersonas() {
  return useQuery({
    queryKey: PERSONA_KEYS.all,
    queryFn: listPersonas,
    select: (data) => data.personas,
    staleTime: 30 * 1000,
  });
}

export function useCreatePersona() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (input: ICreatePersonaInput) => createPersona(input),
    onSuccess: () => qc.invalidateQueries({ queryKey: PERSONA_KEYS.all }),
  });
}

export function useUpdatePersona() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, input }: { id: string; input: IUpdatePersonaInput }) =>
      updatePersona(id, input),
    onSuccess: () => qc.invalidateQueries({ queryKey: PERSONA_KEYS.all }),
  });
}

export function useDeletePersona() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deletePersona(id),
    onMutate: async (id) => {
      await qc.cancelQueries({ queryKey: PERSONA_KEYS.all });
      const previous = qc.getQueryData<{ personas: unknown[] }>(PERSONA_KEYS.all);
      if (previous) {
        qc.setQueryData(PERSONA_KEYS.all, {
          personas: previous.personas.filter((p) => (p as { id: string }).id !== id),
        });
      }
      return { previous };
    },
    onError: (_err, _id, context) => {
      if (context?.previous) {
        qc.setQueryData(PERSONA_KEYS.all, context.previous);
      }
    },
    // No onSettled: we trust the optimistic update on success.
    // Refetching after each delete causes a race condition when two personas
    // are deleted in quick succession — the first refetch would restore the
    // second persona before its own DELETE completes.
  });
}

export function useAdvanceStep3() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: advanceStep3,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["onboarding", "status"] });
    },
  });
}
