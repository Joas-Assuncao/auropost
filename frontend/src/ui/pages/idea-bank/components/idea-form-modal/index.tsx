import type { IIdea } from '@app/entities/idea.entity';
import { useIdeaFormModel } from './model';
import { IdeaFormModalView } from './view';

interface IdeaFormModalProps {
  open: boolean;
  onClose: () => void;
  idea?: IIdea;
}

export function IdeaFormModal({ open, onClose, idea }: IdeaFormModalProps) {
  const model = useIdeaFormModel({ idea, onClose });
  return <IdeaFormModalView open={open} onClose={onClose} model={model} />;
}
