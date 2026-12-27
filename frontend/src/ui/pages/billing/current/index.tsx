import { useBillingCurrentModel } from './model';
import { BillingCurrentView } from './view';

export function BillingCurrentPage() {
  const model = useBillingCurrentModel();
  return <BillingCurrentView {...model} />;
}
