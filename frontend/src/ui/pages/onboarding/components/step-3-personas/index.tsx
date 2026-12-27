import { useStep3Model } from "./model";
import { Step3PersonasView } from "./view";

interface Step3PersonasProps {
  onNext: () => void;
}

export function Step3Personas({ onNext }: Step3PersonasProps) {
  const model = useStep3Model(onNext);
  return <Step3PersonasView {...model} />;
}
