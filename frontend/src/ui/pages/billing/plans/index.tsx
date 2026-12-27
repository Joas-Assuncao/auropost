import { useBillingPlansModel } from './model';
import { BillingPlansView } from './view';

export function BillingPlansPage() {
  const model = useBillingPlansModel();
  return <BillingPlansView {...model} />;
}
