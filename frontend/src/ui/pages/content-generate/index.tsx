import { useContentGenerateModel } from './model';
import { ContentGenerateView } from './view';

export function ContentGeneratePage() {
  const model = useContentGenerateModel();
  return <ContentGenerateView {...model} />;
}
