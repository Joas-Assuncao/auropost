import { useMutation, useQueryClient } from '@tanstack/react-query';

import { ideaService } from '@services/idea';
import type {
  ICreateIdeaInput,
  IIdea,
  IUpdateIdeaInput,
  IdeaStatus,
} from '@app/entities/idea.entity';
import { IDEA_QUERY_KEYS } from './query-keys';

export function useCreateIdea() {
  const queryClient = useQueryClient();

  return useMutation<IIdea, Error, ICreateIdeaInput>({
    mutationFn: (input) => ideaService.createIdea(input),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.all });
    },
  });
}

interface UpdateIdeaVariables {
  id: string;
  data: IUpdateIdeaInput;
}

export function useUpdateIdea() {
  const queryClient = useQueryClient();

  return useMutation<IIdea, Error, UpdateIdeaVariables>({
    mutationFn: ({ id, data }) => ideaService.updateIdea(id, data),
    onSuccess: (idea) => {
      queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.detail(idea.id) });
    },
  });
}

interface UpdateIdeaStatusVariables {
  id: string;
  status: IdeaStatus;
}

export function useUpdateIdeaStatus() {
  const queryClient = useQueryClient();

  return useMutation<IIdea, Error, UpdateIdeaStatusVariables>({
    mutationFn: ({ id, status }) => ideaService.updateIdeaStatus(id, { status }),
    onSuccess: (idea) => {
      queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.detail(idea.id) });
    },
  });
}

export function useDeleteIdea() {
  const queryClient = useQueryClient();

  return useMutation<void, Error, string>({
    mutationFn: (ideaId) => ideaService.deleteIdea(ideaId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.all });
    },
  });
}
