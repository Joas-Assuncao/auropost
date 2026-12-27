import { useTrialLimitModalModel } from './model';
import { TrialLimitModalView } from './view';

export function TrialLimitModal() {
  const model = useTrialLimitModalModel();
  return <TrialLimitModalView model={model} />;
}
