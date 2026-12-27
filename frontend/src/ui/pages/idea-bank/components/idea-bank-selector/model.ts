import { useState, useMemo } from 'react';
import { useIdeas } from '@services/idea/hooks/use-ideas';
import type { IIdea, IIdeaGenerationContext } from '@app/entities/idea.entity';

interface UseIdeaBankSelectorModelProps {
  workspaceId: string;
  onSelect: (context: IIdeaGenerationContext) => void;
  onClose: () => void;
}

export function useIdeaBankSelectorModel({
  workspaceId,
  onSelect,
  onClose,
}: UseIdeaBankSelectorModelProps) {
  const { ideas, isLoading } = useIdeas({ workspaceId, status: 'approved' });

  const [searchText, setSearchText] = useState('');
  const [channelFilter, setChannelFilter] = useState('');

  const filteredIdeas = useMemo(() => {
    return ideas.filter((idea) => {
      const matchesSearch =
        !searchText ||
        idea.title.toLowerCase().includes(searchText.toLowerCase()) ||
        idea.description.toLowerCase().includes(searchText.toLowerCase());

      const matchesChannel =
        !channelFilter || idea.channelSuggestions.includes(channelFilter as IIdea['channelSuggestions'][number]);

      return matchesSearch && matchesChannel;
    });
  }, [ideas, searchText, channelFilter]);

  const handleSelect = (idea: IIdea) => {
    const context: IIdeaGenerationContext = {
      ideaId: idea.id,
      title: idea.title,
      description: idea.description,
      channelSuggestions: idea.channelSuggestions,
      referenceFileUrls: [],
    };
    onSelect(context);
    onClose();
  };

  return {
    ideas: filteredIdeas,
    isLoading,
    searchText,
    onSearchChange: setSearchText,
    channelFilter,
    onChannelFilterChange: setChannelFilter,
    handleSelect,
  };
}

export type IdeaBankSelectorModel = ReturnType<typeof useIdeaBankSelectorModel>;
