import { useStep2VisualModel } from "./model";
import { Step2VisualView } from "./view";

interface Step2VisualProps {
  onNext: () => void;
}

export function Step2Visual({ onNext }: Step2VisualProps) {
  const model = useStep2VisualModel(onNext);
  return <Step2VisualView {...model} />;
}
