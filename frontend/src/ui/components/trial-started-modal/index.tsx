import { useTrialStartedModalModel } from "./model";
import { TrialStartedModalView } from "./view";

export function TrialStartedModal() {
  const model = useTrialStartedModalModel();
  return <TrialStartedModalView model={model} />;
}
