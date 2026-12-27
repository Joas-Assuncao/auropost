import { useParams } from '@tanstack/react-router';
import { ExternalApprovalView } from './view';
import { useExternalApprovalModel } from './model';

export function ExternalApprovalPage() {
  const { token } = useParams({ from: '/external/approval/$token' });
  const model = useExternalApprovalModel(token);
  return <ExternalApprovalView {...model} />;
}
