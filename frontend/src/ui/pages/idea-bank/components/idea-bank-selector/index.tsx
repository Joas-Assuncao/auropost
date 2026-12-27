import type { IIdeaGenerationContext } from '@app/entities/idea.entity';
import { useIdeaBankSelectorModel } from './model';
import { IdeaBankSelectorView } from './view';

interface IdeaBankSelectorProps {
  open: boolean;
  onClose: () => void;
  workspaceId: string;
  onSelect: (context: IIdeaGenerationContext) => void;
}

export function IdeaBankSelector({ open, onClose, workspaceId, onSelect }: IdeaBankSelectorProps) {
  const model = useIdeaBankSelectorModel({ workspaceId, onSelect, onClose });
  return <IdeaBankSelectorView open={open} onClose={onClose} {...model} onSelect={model.handleSelect} />;
}
