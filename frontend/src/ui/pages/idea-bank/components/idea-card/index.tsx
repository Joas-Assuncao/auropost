import type { IIdea, IdeaStatus } from '@app/entities/idea.entity';
import { IdeaCardView } from './view';

interface IdeaCardProps {
  idea: IIdea;
  onStatusChange: (status: IdeaStatus) => void;
  onEdit: () => void;
  onDelete: () => void;
}

export function IdeaCard({ idea, onStatusChange, onEdit, onDelete }: IdeaCardProps) {
  return (
    <IdeaCardView
      idea={idea}
      onStatusChange={onStatusChange}
      onEdit={onEdit}
      onDelete={onDelete}
    />
  );
}
