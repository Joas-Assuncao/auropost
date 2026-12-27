import { useIdeaBankModel } from './model';
import { IdeaBankView } from './view';
import { IdeaFormModal } from './components/idea-form-modal';

export function IdeaBankPage() {
  const model = useIdeaBankModel();
  return (
    <>
      <IdeaBankView {...model} />
      <IdeaFormModal
        open={model.isFormOpen}
        onClose={model.onCloseForm}
        idea={model.editingIdea}
      />
    </>
  );
}
