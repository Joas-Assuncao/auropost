import { useStep1Model } from "./model";
import { Step1BrandView } from "./view";

interface Step1BrandProps {
  onNext: () => void;
}

export function Step1Brand({ onNext }: Step1BrandProps) {
  const model = useStep1Model(onNext);
  return <Step1BrandView {...model} />;
}
