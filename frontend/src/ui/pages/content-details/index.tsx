import { useParams } from '@tanstack/react-router';
import { useContentDetailsPageModel } from './model';
import { ContentDetailsView } from './view';

export function ContentDetailsPage() {
  const { workspaceId, contentId } = useParams({
    from: '/_authenticated/workspaces/$workspaceId/contents/$contentId',
  });
  const model = useContentDetailsPageModel(workspaceId, contentId);
  return <ContentDetailsView {...model} />;
}
